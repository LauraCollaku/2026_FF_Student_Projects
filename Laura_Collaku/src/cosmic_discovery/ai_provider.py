"""Provider-independent, cache-first AI execution."""

import fcntl
import os

from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path
from typing import Protocol

from .ai_cache import (
    DEFAULT_CACHE_PATH,
    prepare_request,
    get_cached_response,
    store_ai_response,
)


AI_EXECUTION_VERSION = "1.0.0"


# ============================================================
# PROVIDER INTERFACE
# ============================================================

class AIProvider(Protocol):

    name: str

    def generate(self, model: str, payload: dict) -> dict:
        """Generate a response using the selected AI provider."""
        ...


class GenerationNotAuthorizedError(RuntimeError):
    """Raised when an uncached request requires authorization."""


class InvalidAIResponseError(ValueError):
    """Raised when a provider returns an invalid response."""


# ============================================================
# REQUEST AND RESPONSE VALIDATION
# ============================================================

def validate_request(request):

    if not isinstance(request, dict):
        raise ValueError("Invalid AI request.")

    normalized = prepare_request(
        request.get("provider"),
        request.get("model"),
        request.get("payload"),
    )

    if normalized != request:
        raise ValueError("Invalid AI request structure or version.")

    return normalized


def validate_response(response):

    if not isinstance(response, dict):
        raise InvalidAIResponseError(
            "AI response must be a dictionary."
        )

    text = response.get("text")

    if not isinstance(text, str) or not text.strip():
        raise InvalidAIResponseError(
            "AI response contains no usable text."
        )

    usage = response.get("usage")

    if not isinstance(usage, dict):
        raise InvalidAIResponseError(
            "AI response contains no usage information."
        )

    for field in ("input_tokens", "output_tokens"):

        value = usage.get(field)

        if type(value) is not int or value < 0:
            raise InvalidAIResponseError(
                f"Invalid token usage: {field}"
            )

    if response.get("status", "completed") != "completed":
        raise InvalidAIResponseError(
            "AI generation did not complete."
        )

    return response


# ============================================================
# CONCURRENT REQUEST PROTECTION
# ============================================================

@contextmanager
def generation_lock(cache_path):
    """Serialize generation across cooperating local processes."""

    path = Path(cache_path).resolve()

    path.parent.mkdir(parents=True, exist_ok=True)

    lock_path = path.with_name(path.name + ".generation.lock")

    descriptor = os.open(
        lock_path,
        os.O_CREAT | os.O_RDWR,
        0o600,
    )

    try:

        fcntl.flock(
            descriptor,
            fcntl.LOCK_EX,
        )

        yield

    finally:

        os.close(descriptor)


# ============================================================
# CACHE HIT RESULT
# ============================================================

def prepare_cache_hit(result):

    validate_response(result["response"])

    return {

        **result,

        "execution_version": AI_EXECUTION_VERSION,

        "execution_status": "cache_hit",

        "provider_called": False,

        # Historical usage remains inside the saved response.
        # This execution consumed no additional provider tokens.

        "current_execution_usage": {

            "input_tokens": 0,

            "output_tokens": 0,

        },

        "scientifically_verified": False,

    }


# ============================================================
# PROVIDER-INDEPENDENT AI EXECUTION
# ============================================================

def execute_ai_request(
    request,
    provider=None,
    *,
    allow_generation=False,
    cache_path=DEFAULT_CACHE_PATH,
):

    if type(allow_generation) is not bool:
        raise ValueError(
            "Generation authorization must be a boolean."
        )

    request = validate_request(request)

    cache_path = Path(cache_path).resolve()

    # --------------------------------------------------------
    # FIRST CACHE LOOKUP
    # --------------------------------------------------------

    with generation_lock(cache_path):
        existing = get_cached_response(
            request,
            cache_path,
        )

    if existing is not None:

        return prepare_cache_hit(existing)

    # --------------------------------------------------------
    # AUTHORIZATION
    # --------------------------------------------------------

    if not allow_generation:

        raise GenerationNotAuthorizedError(
            "No saved response exists. "
            "New AI generation requires authorization."
        )

    if provider is None:

        raise ValueError(
            "An AI provider is required for new generation."
        )

    if provider.name != request["provider"]:

        raise ValueError(
            "AI provider does not match the request."
        )

    # --------------------------------------------------------
    # EXCLUSIVE GENERATION LOCK
    # --------------------------------------------------------

    with generation_lock(cache_path):

        # Another process may have generated the answer
        # while this request was waiting for the lock.

        existing = get_cached_response(
            request,
            cache_path,
        )

        if existing is not None:

            return prepare_cache_hit(existing)

        # ----------------------------------------------------
        # PROVIDER CALL
        # ----------------------------------------------------

        response = provider.generate(

            request["model"],

            deepcopy(request["payload"]),

        )

        validate_response(response)

        current_usage = deepcopy(response["usage"])

        # ----------------------------------------------------
        # PERSISTENT STORAGE
        # ----------------------------------------------------

        stored = store_ai_response(

            request,

            response,

            cache_path,

        )

        return {

            **stored,

            "execution_version": AI_EXECUTION_VERSION,

            "execution_status": (
                "generated_and_stored"
                if stored["new_response_stored"]
                else "generated_existing_response_retained"
            ),

            "provider_called": True,

            "current_execution_usage": current_usage,

            "scientifically_verified": False,

        }

