"""Offline tests for the official OpenAI API integration."""

import json

from types import SimpleNamespace

import httpx2 as httpx
import pytest

from openai import OpenAI

from src.cosmic_discovery.ai_cache import (
    request_fingerprint,
    get_cache_summary,
)

from src.cosmic_discovery.ai_provider import (
    execute_ai_request,
    InvalidAIResponseError,
)

from src.cosmic_discovery.ai_openai import (
    OpenAIProvider,
    prepare_openai_request,
    create_live_openai_provider,
    extract_usage,
)


def make_request(limit=2048):

    return prepare_openai_request(

        model="mock-scientific-model",

        instructions=(
            "Explain scientific concepts using supplied evidence."
        ),

        input_text=(
            "Explain the gravitational radius R_g = GM/c^2."
        ),

        max_output_tokens=limit,

    )


def make_response():

    return {

        "id": "resp_mock_scientific_test",

        "object": "response",

        "created_at": 1700000000,

        "model": "mock-scientific-model",

        "status": "completed",

        "output": [

            {

                "id": "msg_mock",

                "type": "message",

                "role": "assistant",

                "status": "completed",

                "content": [

                    {

                        "type": "output_text",

                        "text": (
                            "The gravitational radius is "
                            "R_g = GM/c^2."
                        ),

                        "annotations": [],

                    },

                ],

            },

        ],

        "usage": {

            "input_tokens": 120,

            "output_tokens": 80,

            "total_tokens": 200,

            "input_tokens_details": {

                "cached_tokens": 0,

            },

            "output_tokens_details": {

                "reasoning_tokens": 30,

            },

        },

    }


@pytest.fixture
def simulated_sdk():

    calls = []

    response_data = make_response()

    def handler(request):

        calls.append({

            "url": str(request.url),

            "body": json.loads(request.content),

        })

        return httpx.Response(

            200,

            json=response_data,

            headers={"x-request-id": "req_mock"},

        )

    # MockTransport does not contact the internet.

    with httpx.Client(

        transport=httpx.MockTransport(handler)

    ) as http_client:

        with OpenAI(

            api_key="sk-fake-offline-test-key",

            base_url="https://api.openai.com/v1",

            max_retries=0,

            http_client=http_client,

        ) as client:

            yield (

                OpenAIProvider(client),

                calls,

                response_data,

            )


def test_request_identity():

    assert request_fingerprint(make_request()) == (
        request_fingerprint(make_request())
    )


def test_output_limit_changes_fingerprint():

    assert request_fingerprint(make_request(1024)) != (
        request_fingerprint(make_request(2048))
    )


@pytest.mark.parametrize(
    "limit",
    [0, -1, 127, 60001, True, 2.5, "2048"],
)
def test_invalid_output_limits(limit):

    with pytest.raises(ValueError):

        make_request(limit)


def test_empty_input_rejected():

    with pytest.raises(ValueError):

        prepare_openai_request(

            "mock-model",

            "Scientific instructions",

            "",

        )


def test_oversized_input_rejected():

    with pytest.raises(ValueError):

        prepare_openai_request(

            "mock-model",

            "Scientific instructions",

            "a" * 100001,

        )


def test_invalid_model_rejected():

    with pytest.raises(ValueError):

        prepare_openai_request(

            "invalid model",

            "Scientific instructions",

            "Scientific input",

        )


def test_live_access_disabled_by_default():

    with pytest.raises(
        RuntimeError,
        match="explicit authorization",
    ):

        create_live_openai_provider()


def test_missing_api_key(monkeypatch):

    monkeypatch.delenv(
        "OPENAI_API_KEY",
        raising=False,
    )

    with pytest.raises(
        RuntimeError,
        match="not configured",
    ):

        create_live_openai_provider(
            allow_live=True
        )


def test_official_sdk_request(simulated_sdk):

    provider, calls, _ = simulated_sdk

    request = make_request()

    result = provider.generate(

        request["model"],

        request["payload"],

    )

    assert result["status"] == "completed"

    assert len(calls) == 1

    assert calls[0]["url"] == (
        "https://api.openai.com/v1/responses"
    )

    body = calls[0]["body"]

    assert body["store"] is False

    assert body["stream"] is False

    assert body["max_output_tokens"] == 2048

    assert body["tools"] == []

    assert result["usage"]["input_tokens"] == 120

    assert result["usage"]["output_tokens"] == 80

    assert result["usage"]["reasoning_tokens"] == 30

    assert result["usage"]["total_tokens"] == 200


def test_cache_first_sdk_execution(
    simulated_sdk,
    tmp_path,
):

    provider, calls, _ = simulated_sdk

    database = tmp_path / "ai_cache.sqlite3"

    request = make_request()

    first = execute_ai_request(

        request,

        provider,

        allow_generation=True,

        cache_path=database,

    )

    for _ in range(100):

        reused = execute_ai_request(

            request,

            cache_path=database,

        )

        assert reused["cache_hit"]

        assert reused["response"] == first["response"]

        assert not reused["provider_called"]

    assert len(calls) == 1

    assert get_cache_summary(
        database
    )["response_count"] == 1


def test_credentials_not_stored(
    simulated_sdk,
    tmp_path,
):

    provider, _, _ = simulated_sdk

    database = tmp_path / "ai_cache.sqlite3"

    result = execute_ai_request(

        make_request(),

        provider,

        allow_generation=True,

        cache_path=database,

    )

    assert "sk-fake-offline-test-key" not in json.dumps(result)

    assert b"sk-fake-offline-test-key" not in database.read_bytes()


def test_unsupported_request_fields(
    simulated_sdk,
):

    provider, calls, _ = simulated_sdk

    request = make_request()

    request["payload"]["tools"] = ["unsupported"]

    with pytest.raises(ValueError):

        provider.generate(

            request["model"],

            request["payload"],

        )

    assert calls == []


def test_missing_usage_not_invented():

    assert extract_usage(
        SimpleNamespace(usage=None)
    ) is None


def test_incomplete_response_not_cached(
    simulated_sdk,
    tmp_path,
):

    provider, calls, data = simulated_sdk

    data["status"] = "incomplete"

    database = tmp_path / "ai_cache.sqlite3"

    with pytest.raises(InvalidAIResponseError):

        execute_ai_request(

            make_request(),

            provider,

            allow_generation=True,

            cache_path=database,

        )

    assert len(calls) == 1

    assert get_cache_summary(
        database
    )["response_count"] == 0


def test_refusal_not_cached(
    simulated_sdk,
    tmp_path,
):

    provider, calls, data = simulated_sdk

    data["output"][0]["content"] = [{

        "type": "refusal",

        "refusal": "Simulated refusal.",

    }]

    database = tmp_path / "ai_cache.sqlite3"

    with pytest.raises(InvalidAIResponseError):

        execute_ai_request(

            make_request(),

            provider,

            allow_generation=True,

            cache_path=database,

        )

    assert len(calls) == 1

    assert get_cache_summary(
        database
    )["response_count"] == 0



@pytest.mark.parametrize(
    "limit",
    [128, 32768, 32769, 59999, 60000],
)
def test_extended_valid_output_limits(limit):
    from cosmic_discovery.ai_openai import (
        prepare_openai_request,
    )

    request = prepare_openai_request(
        model="gpt-5.4-mini",
        instructions="Synthetic offline test.",
        input_text="Test input.",
        max_output_tokens=limit,
    )

    assert request["payload"]["max_output_tokens"] == limit
