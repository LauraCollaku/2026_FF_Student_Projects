"""Budget-controlled AI generation of scientific educational drafts."""

import json

from copy import deepcopy

from . import ai_budget

from .ai_openai import prepare_openai_request

from .ai_provider import validate_response

from .educational_generation import (
    prepare_generation_request,
    validate_generation_response,
    EducationalGenerationError,
    fingerprint,
)


BRIDGE_VERSION = "1.0.0"


def prepare_educational_openai_request(
    packet,
    *,
    model,
    max_output_tokens=2048,
):

    educational_request = prepare_generation_request(
        packet
    )

    payload = deepcopy(educational_request)

    instructions = payload.pop("instructions")

    provider_request = prepare_openai_request(
        model=model,
        instructions=instructions,
        input_text=json.dumps(
            payload,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
            separators=(",", ":"),
        ),
        max_output_tokens=max_output_tokens,
    )

    return educational_request, provider_request


def reject_duplicate_keys(pairs):

    result = {}

    for key, value in pairs:

        if key in result:

            raise EducationalGenerationError(
                f"Duplicate JSON key: {key}"
            )

        result[key] = value

    return result


def reject_nonfinite(value):

    raise EducationalGenerationError(
        f"Nonfinite JSON value: {value}"
    )


def parse_educational_response(text):

    if not isinstance(text, str):

        raise EducationalGenerationError(
            "Expected textual JSON response."
        )

    if len(text) > 1000000:

        raise EducationalGenerationError(
            "Educational response exceeds size limit."
        )

    try:

        response = json.loads(
            text,
            object_pairs_hook=reject_duplicate_keys,
            parse_constant=reject_nonfinite,
        )

    except json.JSONDecodeError as error:

        raise EducationalGenerationError(
            "Model response is not valid JSON."
        ) from error

    if not isinstance(response, dict):

        raise EducationalGenerationError(
            "Expected a JSON object."
        )

    return response


def extract_provider_response(result):

    if isinstance(result.get("response"), dict):

        response = result["response"]

    elif "text" in result and "usage" in result:

        response = result

    else:

        raise EducationalGenerationError(
            "Unrecognized provider result structure. "
            f"Available fields: {sorted(result)}"
        )

    return validate_response(response)


def generate_educational_chapter(
    packet,
    *,
    model,
    provider=None,
    allow_generation=False,
    max_output_tokens=2048,
    budget_microusd=0,
    input_price_per_million=None,
    output_price_per_million=None,
    cache_path=ai_budget.DEFAULT_CACHE_PATH,
    ledger_path=ai_budget.DEFAULT_LEDGER_PATH,
):

    if type(allow_generation) is not bool:

        raise ValueError(
            "Generation authorization must be boolean."
        )

    educational_request, provider_request = (
        prepare_educational_openai_request(
            packet,
            model=model,
            max_output_tokens=max_output_tokens,
        )
    )

    result = ai_budget.execute_budgeted_openai_request(
        provider_request,
        provider=provider if allow_generation else None,
        allow_generation=allow_generation,
        budget_microusd=budget_microusd,
        input_price_per_million=input_price_per_million,
        output_price_per_million=output_price_per_million,
        cache_path=cache_path,
        ledger_path=ledger_path,
    )

    response = extract_provider_response(result)

    parsed = parse_educational_response(
        response["text"]
    )

    draft = validate_generation_response(
        educational_request,
        parsed,
    )

    return {

        "bridge_version": BRIDGE_VERSION,

        "generation_request_fingerprint":
            fingerprint(educational_request),

        "provider_request_fingerprint":
            fingerprint(provider_request),

        "requested_model": model,

        "resolved_model":
            response.get("resolved_model"),

        "execution_status":
            result["execution_status"],

        "provider_called":
            result["provider_called"],

        "current_execution_usage":
            deepcopy(result["current_execution_usage"]),

        "spending_summary":
            deepcopy(result["spending_summary"]),

        "educational_draft": draft,

        "editorial_status": "draft",

        "scientifically_verified": False,

        "educational_content_approved": False,

        "review_required": True,
    }
