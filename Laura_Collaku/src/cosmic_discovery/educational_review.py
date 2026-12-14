"""Quality assessment of autonomous scientific educational drafts."""

from copy import deepcopy
from collections import Counter

from .educational_generation import (
    fingerprint,
    validate_generation_response,
)


REVIEW_VERSION = "1.0.0"


COMPREHENSIVE_PROFILE = {
    "minimum_sections": 10,
    "minimum_worked_examples": 5,
    "minimum_exercises": 12,
    "required_levels": [
        "beginner",
        "intermediate",
        "advanced",
    ],
    "target_calculated_graphs": 2,
}


def build_educational_review(
    request,
    draft,
    *,
    editorial_findings=(),
):

    reconstructed = validate_generation_response(
        request,
        draft["chapter"],
    )

    if reconstructed != draft:
        raise ValueError(
            "Educational draft integrity mismatch."
        )

    chapter = draft["chapter"]

    profile = deepcopy(COMPREHENSIVE_PROFILE)

    available_ids = {
        item["evidence_id"]
        for item in request["source_evidence"]
    }

    used_ids = set(draft["used_evidence_ids"])

    levels = Counter(
        section["level"]
        for section in chapter["sections"]
    )

    metrics = {
        "section_count": len(chapter["sections"]),
        "worked_example_count": len(
            chapter["worked_examples"]
        ),
        "exercise_count": len(
            chapter["exercises"]
        ),
        "level_distribution": dict(levels),
        "available_evidence_count": len(available_ids),
        "used_evidence_count": len(used_ids),
        "unused_evidence_ids": sorted(
            available_ids - used_ids
        ),
        "section_word_count": sum(
            len(section["content_markdown"].split())
            for section in chapter["sections"]
        ),
    }

    gaps = []

    for field, target in (
        ("section_count", profile["minimum_sections"]),
        (
            "worked_example_count",
            profile["minimum_worked_examples"],
        ),
        ("exercise_count", profile["minimum_exercises"]),
    ):

        if metrics[field] < target:

            gaps.append({
                "metric": field,
                "current": metrics[field],
                "target": target,
                "missing": target - metrics[field],
            })

    missing_levels = [
        level
        for level in profile["required_levels"]
        if levels[level] == 0
    ]

    findings = deepcopy(list(editorial_findings))

    seen = set()

    for finding in findings:

        identity = finding["finding_id"]

        if identity in seen:
            raise ValueError(
                "Duplicate editorial finding."
            )

        seen.add(identity)

        if finding["severity"] not in (
            "minor",
            "major",
            "critical",
        ):
            raise ValueError(
                "Invalid editorial severity."
            )

        if not set(finding["evidence_ids"]) <= available_ids:
            raise ValueError(
                "Unknown editorial evidence reference."
            )

        for field in ("observation", "revision_action"):

            if not isinstance(finding[field], str):
                raise ValueError(
                    "Editorial finding must contain text."
                )

            if not finding[field].strip():
                raise ValueError(
                    "Empty editorial finding."
                )

    revision_required = bool(
        gaps or missing_levels or findings
    )

    return {
        "review_version": REVIEW_VERSION,
        "topic_key": draft["topic_key"],
        "draft_id": fingerprint(draft),
        "request_fingerprint": fingerprint(request),
        "quality_profile": profile,
        "automatic_metrics": metrics,
        "structural_quality_gaps": gaps,
        "missing_educational_levels": missing_levels,
        "editorial_findings": findings,
        "review_status": (
            "revision_required"
            if revision_required
            else "awaiting_scientific_review"
        ),
        "scientific_accuracy_automatically_verified": False,
        "editorial_findings_independently_verified": False,
        "scientifically_verified": False,
        "educational_content_approved": False,
        "review_required": True,
    }


def prepare_revision_plan(review):

    profile = review["quality_profile"]

    return {
        "revision_plan_version": "1.0.0",
        "topic_key": review["topic_key"],
        "original_draft_id": review["draft_id"],
        "review_fingerprint": fingerprint(review),
        "educational_targets": {
            "minimum_sections": profile[
                "minimum_sections"
            ],
            "minimum_worked_examples": profile[
                "minimum_worked_examples"
            ],
            "minimum_exercises": profile[
                "minimum_exercises"
            ],
            "required_levels": profile[
                "required_levels"
            ],
        },
        "revision_actions": [
            {
                "finding_id": finding["finding_id"],
                "severity": finding["severity"],
                "instruction": finding["revision_action"],
                "evidence_ids": finding["evidence_ids"],
            }
            for finding in review["editorial_findings"]
        ],
        "separate_computational_tasks": [
            "Develop independently testable numerical examples.",
            "Generate scientific graphs using validated Python models.",
            "Verify numerical outputs before publication.",
        ],
        "graph_target": profile[
            "target_calculated_graphs"
        ],
        "scientific_policy": {
            "preserve_original_draft": True,
            "do_not_invent_measurements": True,
            "do_not_invent_references": True,
            "require_evidence_for_research_claims": True,
            "require_independent_scientific_review": True,
            "do_not_require_irrelevant_evidence": True,
        },
        "live_generation_authorized": False,
        "scientifically_verified": False,
    }
