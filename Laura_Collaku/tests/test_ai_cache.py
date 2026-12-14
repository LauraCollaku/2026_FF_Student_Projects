"""Regression tests for persistent AI response storage."""

import sqlite3

from contextlib import closing

import pytest

from src.cosmic_discovery.ai_cache import (
    prepare_request,
    request_fingerprint,
    initialize_ai_cache,
    get_cached_response,
    store_ai_response,
    get_cache_summary,
)


@pytest.fixture
def cache_path(tmp_path):

    return tmp_path / "test_ai_cache.sqlite3"


def make_request(model="mock-scientific-model"):

    return prepare_request(

        provider="mock",

        model=model,

        payload={

            "task": "scientific_explanation",

            "object": "Cygnus X-1",

            "topic": "Gravitational radius",

            "evidence_version": "test-evidence-v1",

            "prompt_version": "1.0.0",

        },

    )


def make_response():

    return {

        "text": "The gravitational radius is R_g = GM/c^2.",

        "usage": {

            "input_tokens": 0,

            "output_tokens": 0,

        },

        "mock_response": True,

    }


def test_deterministic_request_fingerprint():

    assert request_fingerprint(
        make_request()
    ) == request_fingerprint(
        make_request()
    )


def test_dictionary_order_does_not_change_fingerprint():

    first = prepare_request(
        "mock", "model", {"a": 1, "b": 2}
    )

    second = prepare_request(
        "mock", "model", {"b": 2, "a": 1}
    )

    assert request_fingerprint(first) == (
        request_fingerprint(second)
    )


def test_model_change_changes_fingerprint():

    assert request_fingerprint(

        make_request("model-a")

    ) != request_fingerprint(

        make_request("model-b")

    )


def test_provider_change_changes_fingerprint():

    first = prepare_request("provider-a", "model", {})

    second = prepare_request("provider-b", "model", {})

    assert request_fingerprint(first) != (
        request_fingerprint(second)
    )


@pytest.mark.parametrize(
    "field,value",
    [

        ("topic", "Accretion physics"),

        ("evidence_version", "test-evidence-v2"),

        ("prompt_version", "2.0.0"),

        ("reasoning_effort", "high"),

    ],
)
def test_request_changes_invalidate_cache(field, value):

    first = make_request()

    second = make_request()

    second["payload"][field] = value

    assert request_fingerprint(first) != (
        request_fingerprint(second)
    )


def test_request_independent_of_original_payload():

    payload = {"topic": "Black holes"}

    request = prepare_request(
        "mock", "model", payload
    )

    payload["topic"] = "Galaxies"

    assert request["payload"]["topic"] == "Black holes"


def test_invalid_provider_rejected():

    with pytest.raises(ValueError):

        prepare_request("", "model", {})


def test_invalid_model_rejected():

    with pytest.raises(ValueError):

        prepare_request("mock", "", {})


def test_invalid_payload_rejected():

    with pytest.raises(ValueError):

        prepare_request("mock", "model", [])


def test_nonfinite_values_rejected():

    with pytest.raises(ValueError):

        prepare_request(
            "mock",
            "model",
            {"temperature": float("nan")},
        )


def test_initialization_is_idempotent(cache_path):

    initialize_ai_cache(cache_path)

    initialize_ai_cache(cache_path)

    assert cache_path.exists()


def test_missing_cache_returns_none(cache_path):

    assert get_cached_response(
        make_request(),
        cache_path,
    ) is None

    assert not cache_path.exists()


def test_empty_cache_returns_none(cache_path):

    initialize_ai_cache(cache_path)

    assert get_cached_response(
        make_request(),
        cache_path,
    ) is None


def test_response_storage(cache_path):

    result = store_ai_response(

        make_request(),

        make_response(),

        cache_path,

    )

    assert result["new_response_stored"]

    assert not result["cache_hit"]

    assert result["response"] == make_response()


def test_persistent_response_retrieval(cache_path):

    store_ai_response(
        make_request(),
        make_response(),
        cache_path,
    )

    result = get_cached_response(
        make_request(),
        cache_path,
    )

    assert result["cache_hit"]

    assert result["response"] == make_response()

    assert result["response_integrity_verified"]

    assert not result["scientifically_verified"]


def test_duplicate_response_not_inserted(cache_path):

    store_ai_response(
        make_request(),
        make_response(),
        cache_path,
    )

    result = store_ai_response(
        make_request(),
        make_response(),
        cache_path,
    )

    assert not result["new_response_stored"]

    assert result["existing_response_reused"]

    assert get_cache_summary(
        cache_path
    )["response_count"] == 1


def test_existing_response_not_overwritten(cache_path):

    original = make_response()

    store_ai_response(
        make_request(),
        original,
        cache_path,
    )

    result = store_ai_response(

        make_request(),

        {"text": "A different generated answer."},

        cache_path,

    )

    assert result["response"] == original

    assert not result["new_response_stored"]


def test_different_requests_stored_separately(cache_path):

    store_ai_response(

        make_request("model-a"),

        make_response(),

        cache_path,

    )

    store_ai_response(

        make_request("model-b"),

        make_response(),

        cache_path,

    )

    assert get_cache_summary(
        cache_path
    )["response_count"] == 2


def test_invalid_response_rejected(cache_path):

    with pytest.raises(ValueError):

        store_ai_response(
            make_request(),
            "Invalid response",
            cache_path,
        )


def test_corrupted_response_detected(cache_path):

    store_ai_response(
        make_request(),
        make_response(),
        cache_path,
    )

    with closing(sqlite3.connect(cache_path)) as connection:

        with connection:

            connection.execute("""
                UPDATE ai_responses
                SET response_json = '{"text":"corrupted"}'
            """)

    with pytest.raises(
        ValueError,
        match="integrity mismatch",
    ):

        get_cached_response(
            make_request(),
            cache_path,
        )


def test_cache_inventory(cache_path):

    store_ai_response(
        make_request(),
        make_response(),
        cache_path,
    )

    summary = get_cache_summary(cache_path)

    assert summary["response_count"] == 1

    assert summary["stored_response_bytes"] > 0

    assert summary["models"][0]["provider"] == "mock"

    assert summary["models"][0]["response_count"] == 1


def test_empty_inventory(cache_path):

    result = get_cache_summary(cache_path)

    assert result["response_count"] == 0

    assert result["models"] == []

