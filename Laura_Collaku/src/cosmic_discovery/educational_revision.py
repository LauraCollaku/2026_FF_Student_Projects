"""Prepare and validate revised scientific educational chapters."""

import json

from copy import deepcopy

from .educational_generation import (
    prepare_generation_request,
    validate_generation_response,
    EducationalGenerationError,
    fingerprint,
)

from .educational_review import (
    build_educational_review,
    prepare_revision_plan,
)

from .ai_openai import prepare_openai_request


REVISION_VERSION = "2.0.0"


def prepare_revision_request(
    packet,
    original_request,
    original_draft,
    review,
    plan,
    *,
    model,
    max_output_tokens=12000,
):

    reconstructed_review = build_educational_review(
        original_request,
        original_draft,
        editorial_findings=review["editorial_findings"],
    )

    if reconstructed_review != review:
        raise EducationalGenerationError(
            "Original educational review mismatch."
        )

    if prepare_revision_plan(review) != plan:
        raise EducationalGenerationError(
            "Revision plan integrity mismatch."
        )

    if packet["topic_key"] != original_draft["topic_key"]:
        raise EducationalGenerationError(
            "Scientific topic mismatch."
        )

    original_evidence = {
        item["evidence_id"]: item
        for item in original_request["source_evidence"]
    }

    revised_evidence = {
        item["evidence_id"]: item
        for item in packet["passages"]
    }

    for identity, passage in original_evidence.items():

        if revised_evidence.get(identity) != passage:

            raise EducationalGenerationError(
                "Original scientific evidence was modified."
            )

    educational_request = prepare_generation_request(
        packet,
        max_characters=60000,
    )

    revision_requirements = """
Produce a comprehensive replacement educational chapter,
not a short summary of the scientific publications.

MANDATORY EDUCATIONAL REQUIREMENTS:

1. Include at least ten substantial educational sections.

2. Cover beginner, intermediate and advanced levels.

3. Include at least three detailed mathematical derivations.
   Show intermediate steps, define notation, explain physical
   assumptions and discuss limiting cases.

4. Include at least five genuinely numerical worked examples.
   Each example must contain numerical inputs, calculations,
   appropriate units, results and physical interpretation.
   Clearly label hypothetical inputs.

5. Include at least twelve exercises with solutions.
   Progress from conceptual understanding to advanced
   mathematical problem solving.

6. Compare scientific publications explicitly.
   Distinguish their assumptions, methodologies, conclusions
   and limitations.

7. Do not generalize a conclusion from one publication
   to all astrophysical systems.

8. Explain uncertainty propagation and parameter degeneracy.

9. Clearly distinguish source-supported scientific statements
   from supplementary educational theory.

10. If the evidence is insufficient to support a quantitative
    research conclusion, explain the missing evidence rather
    than inventing a result.

11. Do not invent observational measurements, references,
    publication identifiers or scientific verification.

12. Mathematical calculations must be transparent and
    independently reproducible.

13. Do not generate executable code or claim to have
    generated numerical graphs.

14. Aim for substantial university-level depth while
    retaining accessible beginner explanations.

The educational targets are minimum requirements,
not substitutes for scientific accuracy.

The chapter remains an unapproved scientific draft.
""".strip()

    educational_request["instructions"] += (
        "\n\n" + revision_requirements
        + "\n\nEDITORIAL REVISION ACTIONS:\n"
        + json.dumps(
            plan["revision_actions"],
            ensure_ascii=False,
            sort_keys=True,
        )
    )

    educational_request["revision_version"] = (
        REVISION_VERSION
    )

    educational_request["original_draft_id"] = (
        fingerprint(original_draft)
    )

    educational_request["review_fingerprint"] = (
        fingerprint(review)
    )

    educational_request["educational_targets"] = (
        deepcopy(plan["educational_targets"])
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


def validate_revision_response(request, response):

    draft = validate_generation_response(
        request,
        response,
    )

    targets = request["educational_targets"]

    checks = (
        ("sections", "minimum_sections"),
        ("worked_examples", "minimum_worked_examples"),
        ("exercises", "minimum_exercises"),
    )

    gaps = []

    for category, target in checks:

        if len(response[category]) < targets[target]:

            gaps.append(
                f"{category}: "
                f"{len(response[category])}/{targets[target]}"
            )

    levels = {
        section["level"]
        for section in response["sections"]
    }

    missing_levels = (
        set(targets["required_levels"]) - levels
    )

    if missing_levels:

        gaps.append(
            "Missing educational levels: "
            + ", ".join(sorted(missing_levels))
        )

    if gaps:

        raise EducationalGenerationError(
            "Comprehensive educational targets not met: "
            + "; ".join(gaps)
        )

    draft["revision_version"] = REVISION_VERSION

    draft["original_draft_id"] = (
        request["original_draft_id"]
    )

    draft["review_fingerprint"] = (
        request["review_fingerprint"]
    )

    draft["comprehensive_count_validation_passed"] = True

    draft["numerical_accuracy_verified"] = False

    draft["mathematical_derivations_verified"] = False

    return draft
