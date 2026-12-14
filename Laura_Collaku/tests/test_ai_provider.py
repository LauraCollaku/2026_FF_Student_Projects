"""Tests for cache-first AI execution."""

from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest

from src.cosmic_discovery.ai_cache import (
    prepare_request,
    get_cache_summary,
)

from src.cosmic_discovery.ai_provider import (
    execute_ai_request,
    GenerationNotAuthorizedError,
    InvalidAIResponseError,
)


class MockProvider:

    name = "mock"

    def __init__(self):
        self.call_count = 0

    def generate(self, model, payload):

        self.call_count += 1

        return {

            "text": "The gravitational radius is R_g = GM/c^2.",

            "usage": {

                "input_tokens": 120,

                "output_tokens": 50,

            },

            "mock_response": True,

        }


@pytest.fixture
def database(tmp_path):

    return tmp_path / "ai_cache.sqlite3"


@pytest.fixture
def request_data():

    return prepare_request(

        "mock",

        "scientific-test-model",

        {

            "task": "scientific_explanation",

            "topic": "Gravitational radius",

            "prompt_version": "1.0.0",

        },

    )


def test_generation_disabled_by_default(
    database,
    request_data,
):

    provider = MockProvider()

    with pytest.raises(GenerationNotAuthorizedError):

        execute_ai_request(
            request_data,
            provider,
            cache_path=database,
        )

    assert provider.call_count == 0

    assert not database.exists()


def test_authorized_generation(database, request_data):

    provider = MockProvider()

    result = execute_ai_request(

        request_data,

        provider,

        allow_generation=True,

        cache_path=database,

    )

    assert provider.call_count == 1

    assert result["provider_called"]

    assert result["new_response_stored"]

    assert result["execution_status"] == (
        "generated_and_stored"
    )

    assert not result["scientifically_verified"]


def test_cache_first_execution(database, request_data):

    provider = MockProvider()

    execute_ai_request(

        request_data,
        provider,

        allow_generation=True,
        cache_path=database,

    )

    for _ in range(100):

        result = execute_ai_request(

            request_data,
            provider,

            allow_generation=True,
            cache_path=database,

        )

        assert result["cache_hit"]

        assert not result["provider_called"]

    assert provider.call_count == 1

    assert get_cache_summary(
        database
    )["response_count"] == 1


def test_offline_retrieval(database, request_data):

    provider = MockProvider()

    original = execute_ai_request(

        request_data,
        provider,

        allow_generation=True,
        cache_path=database,

    )

    reused = execute_ai_request(

        request_data,

        cache_path=database,

    )

    assert reused["response"] == original["response"]

    assert reused["cache_hit"]

    assert not reused["provider_called"]


def test_usage_not_counted_twice(database, request_data):

    provider = MockProvider()

    generated = execute_ai_request(

        request_data,
        provider,

        allow_generation=True,
        cache_path=database,

    )

    reused = execute_ai_request(

        request_data,

        cache_path=database,

    )

    assert generated["current_execution_usage"] == {

        "input_tokens": 120,
        "output_tokens": 50,

    }

    assert reused["current_execution_usage"] == {

        "input_tokens": 0,
        "output_tokens": 0,

    }

    # Historical usage remains available for auditing.

    assert reused["response"]["usage"] == (

        generated["response"]["usage"]

    )


def test_provider_mismatch(database, request_data):

    provider = MockProvider()

    provider.name = "different-provider"

    with pytest.raises(
        ValueError,
        match="does not match",
    ):

        execute_ai_request(

            request_data,
            provider,

            allow_generation=True,
            cache_path=database,

        )

    assert provider.call_count == 0


def test_provider_required(database, request_data):

    with pytest.raises(
        ValueError,
        match="provider is required",
    ):

        execute_ai_request(

            request_data,

            allow_generation=True,
            cache_path=database,

        )


def test_invalid_authorization(database, request_data):

    with pytest.raises(
        ValueError,
        match="must be a boolean",
    ):

        execute_ai_request(

            request_data,
            MockProvider(),

            allow_generation="yes",
            cache_path=database,

        )


def test_invalid_response_not_cached(
    database,
    request_data,
):

    provider = MockProvider()

    provider.generate = lambda model, payload: {

        "text": "",

        "usage": {

            "input_tokens": 10,
            "output_tokens": 0,

        },

    }

    with pytest.raises(InvalidAIResponseError):

        execute_ai_request(

            request_data,
            provider,

            allow_generation=True,
            cache_path=database,

        )

    assert get_cache_summary(
        database
    )["response_count"] == 0


def test_incomplete_response_not_cached(
    database,
    request_data,
):

    provider = MockProvider()

    provider.generate = lambda model, payload: {

        "text": "Incomplete scientific explanation.",

        "status": "incomplete",

        "usage": {

            "input_tokens": 120,
            "output_tokens": 50,

        },

    }

    with pytest.raises(InvalidAIResponseError):

        execute_ai_request(

            request_data,
            provider,

            allow_generation=True,
            cache_path=database,

        )

    assert get_cache_summary(
        database
    )["response_count"] == 0


def test_provider_failure_not_retried(
    database,
    request_data,
):

    provider = MockProvider()

    def fail(model, payload):

        provider.call_count += 1

        raise RuntimeError("Simulated provider failure.")

    provider.generate = fail

    with pytest.raises(
        RuntimeError,
        match="Simulated provider failure",
    ):

        execute_ai_request(

            request_data,
            provider,

            allow_generation=True,
            cache_path=database,

        )

    assert provider.call_count == 1


def test_provider_cannot_mutate_original_request(
    database,
    request_data,
):

    provider = MockProvider()

    original_generate = provider.generate

    def mutate(model, payload):

        payload["topic"] = "Modified topic"

        return original_generate(model, payload)

    provider.generate = mutate

    execute_ai_request(

        request_data,
        provider,

        allow_generation=True,
        cache_path=database,

    )

    assert request_data["payload"]["topic"] == (
        "Gravitational radius"
    )


def test_concurrent_requests_generate_once(
    database,
    request_data,
):

    provider = MockProvider()

    barrier = Barrier(8)

    def run():

        barrier.wait(timeout=10)

        return execute_ai_request(

            request_data,
            provider,

            allow_generation=True,
            cache_path=database,

        )

    with ThreadPoolExecutor(max_workers=8) as executor:

        futures = [

            executor.submit(run)

            for _ in range(8)

        ]

        results = [

            future.result(timeout=30)

            for future in futures

        ]

    assert provider.call_count == 1

    assert sum(

        result["provider_called"]

        for result in results

    ) == 1

    assert sum(

        result["cache_hit"]

        for result in results

    ) == 7

    assert get_cache_summary(
        database
    )["response_count"] == 1


def test_all_execution_cache_lookups_are_locked(
    database,
    request_data,
    monkeypatch,
):
    from contextlib import contextmanager
    import src.cosmic_discovery.ai_provider as engine

    original_lock = engine.generation_lock
    original_lookup = engine.get_cached_response

    active_locks = 0
    lookup_count = 0

    @contextmanager
    def tracked_lock(path):
        nonlocal active_locks

        with original_lock(path):
            active_locks += 1
            try:
                yield
            finally:
                active_locks -= 1

    def protected_lookup(*args, **kwargs):
        nonlocal lookup_count

        assert active_locks > 0, "Unprotected cache lookup"

        lookup_count += 1

        return original_lookup(*args, **kwargs)

    monkeypatch.setattr(
        engine,
        "generation_lock",
        tracked_lock,
    )

    monkeypatch.setattr(
        engine,
        "get_cached_response",
        protected_lookup,
    )

    provider = MockProvider()

    first = engine.execute_ai_request(
        request_data,
        provider,
        allow_generation=True,
        cache_path=database,
    )

    second = engine.execute_ai_request(
        request_data,
        cache_path=database,
    )

    assert first["provider_called"]
    assert second["cache_hit"]
    assert provider.call_count == 1
    assert lookup_count == 3
    assert active_locks == 0
