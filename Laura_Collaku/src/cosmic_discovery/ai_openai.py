"""Secure OpenAI Responses API adapter for Cosmic Discovery."""

import os
import re

from .ai_cache import prepare_request


OPENAI_ADAPTER_VERSION = "1.0.0"

OPENAI_BASE_URL = "https://api.openai.com/v1"

MIN_OUTPUT_TOKENS = 128
MAX_OUTPUT_TOKENS = 60000

MAX_INPUT_CHARACTERS = 100_000

REQUEST_TIMEOUT_SECONDS = 1800


# ============================================================
# SCIENTIFIC REQUEST VALIDATION
# ============================================================

def validate_openai_payload(payload):

    if not isinstance(payload, dict):
        raise ValueError("Invalid OpenAI payload.")

    required_fields = {
        "adapter_version",
        "instructions",
        "input",
        "max_output_tokens",
    }

    optional_fields = {"reasoning_effort", "verbosity"}

    if not required_fields <= set(payload) <= required_fields | optional_fields:
        raise ValueError("Unsupported OpenAI request fields.")

    if payload["adapter_version"] != OPENAI_ADAPTER_VERSION:
        raise ValueError("Unsupported adapter version.")

    for field in ("instructions", "input"):

        value = payload[field]

        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Invalid text field: {field}")

    character_count = (
        len(payload["instructions"])
        + len(payload["input"])
    )

    for field, allowed in (
        ("reasoning_effort", ("low", "medium", "high", "xhigh")),
        ("verbosity", ("low", "medium", "high")),
    ):
        if field in payload and payload[field] not in allowed:
            raise ValueError(f"Invalid {field}.")

    input_limit = 240_000 if "reasoning_effort" in payload else MAX_INPUT_CHARACTERS
    if character_count > input_limit:
        raise ValueError("Scientific input exceeds local limit.")

    limit = payload["max_output_tokens"]

    if type(limit) is not int:
        raise ValueError("Output token limit must be an integer.")

    if not MIN_OUTPUT_TOKENS <= limit <= MAX_OUTPUT_TOKENS:
        raise ValueError("Output token limit outside allowed range.")

    return payload


def validate_model(model):

    if not isinstance(model, str):
        raise ValueError("Invalid OpenAI model.")

    if not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", model):
        raise ValueError("Invalid OpenAI model identifier.")

    return model


def prepare_openai_request(
    model,
    instructions,
    input_text,
    *,
    max_output_tokens=2048,
    reasoning_effort=None,
    verbosity=None,
):

    validate_model(model)

    payload = {

        "adapter_version": OPENAI_ADAPTER_VERSION,

        "instructions": instructions,

        "input": input_text,

        "max_output_tokens": max_output_tokens,

    }

    if reasoning_effort is not None:
        payload["reasoning_effort"] = reasoning_effort
    if verbosity is not None:
        payload["verbosity"] = verbosity

    validate_openai_payload(payload)

    return prepare_request(

        provider="openai",

        model=model,

        payload=payload,

    )


# ============================================================
# TOKEN CONSUMPTION EXTRACTION
# ============================================================

def extract_usage(response):

    usage = getattr(response, "usage", None)

    if usage is None:
        return None

    result = {

        "input_tokens":
            getattr(usage, "input_tokens", None),

        "output_tokens":
            getattr(usage, "output_tokens", None),

        "total_tokens":
            getattr(usage, "total_tokens", None),

    }

    input_details = getattr(
        usage, "input_tokens_details", None
    )

    output_details = getattr(
        usage, "output_tokens_details", None
    )

    result["cached_input_tokens"] = getattr(
        input_details, "cached_tokens", None
    )

    result["reasoning_tokens"] = getattr(
        output_details, "reasoning_tokens", None
    )

    return result


def contains_refusal(response):

    for item in getattr(response, "output", None) or []:

        for content in getattr(item, "content", None) or []:

            if getattr(content, "type", None) == "refusal":
                return True

    return False


# ============================================================
# OPENAI PROVIDER ADAPTER
# ============================================================

class OpenAIProvider:

    name = "openai"

    def __init__(self, client):

        # The client is injected for offline testing.
        self._client = client

    def generate(self, model, payload):

        validate_model(model)

        validate_openai_payload(payload)

        options = {}
        if "reasoning_effort" in payload:
            options["reasoning"] = {"effort": payload["reasoning_effort"]}
        if "verbosity" in payload:
            options["text"] = {"verbosity": payload["verbosity"]}

        response = self._client.responses.create(

            model=model,

            instructions=payload["instructions"],

            input=payload["input"],

            max_output_tokens=payload["max_output_tokens"],

            store=False,

            stream=False,

            tools=[],
            **options,

        )

        status = getattr(response, "status", None)

        if contains_refusal(response):
            status = "refused"

        return {

            "adapter_version": OPENAI_ADAPTER_VERSION,

            "provider": self.name,

            "requested_model": model,

            "resolved_model": getattr(response, "model", None),

            "provider_response_id": getattr(response, "id", None),

            "provider_request_id":
                getattr(response, "_request_id", None),

            "status": status,

            "text": getattr(response, "output_text", ""),

            "usage": extract_usage(response),

            "scientifically_verified": False,

        }

    def close(self):

        self._client.close()


# ============================================================
# SECURE LIVE CLIENT CONFIGURATION
# ============================================================

def create_live_openai_provider(*, allow_live=False):

    if allow_live is not True:
        raise RuntimeError(
            "Live OpenAI access requires explicit authorization."
        )

    api_key = os.environ.get("OPENAI_API_KEY", "").strip()

    if not api_key:
        raise RuntimeError(
            "OPENAI_API_KEY environment variable is not configured."
        )

    from openai import OpenAI

    import httpx2 as httpx

    transport_client = httpx.Client(

        trust_env=False,

        follow_redirects=False,

        timeout=REQUEST_TIMEOUT_SECONDS,

    )

    try:

        client = OpenAI(

            api_key=api_key,

            base_url=OPENAI_BASE_URL,

            max_retries=0,

            timeout=REQUEST_TIMEOUT_SECONDS,

            http_client=transport_client,

        )

    except Exception:

        transport_client.close()

        raise

    return OpenAIProvider(client)

