"""Attach traceable educational drafts to scientific books."""

import json

from copy import deepcopy
from hashlib import sha256
from pathlib import Path

from .educational_synthesis import (
    build_educational_draft,
    render_educational_markdown,
)

from .scientific_evidence import load_scientific_evidence


INTEGRATION_VERSION = "1.0.0"


class EducationalBookIntegrationError(RuntimeError):
    """Invalid educational draft integration."""


def require(condition, message):

    if not condition:
        raise EducationalBookIntegrationError(message)


def canonical_fingerprint(value):

    content = json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    ).encode("utf-8")

    return sha256(content).hexdigest()


def validate_local_draft(
    draft_directory,
    evidence_directory,
):

    directory = Path(draft_directory)

    plan = json.loads(
        (directory / "lesson_plan.json").read_text(
            encoding="utf-8"
        )
    )

    draft = json.loads(
        (directory / "chapter.json").read_text(
            encoding="utf-8"
        )
    )

    evidence = load_scientific_evidence(
        evidence_directory
    )

    reconstructed = build_educational_draft(
        evidence,
        plan,
    )

    require(
        draft == reconstructed,
        "Saved chapter differs from reconstructed evidence.",
    )

    markdown = (
        directory / "chapter.md"
    ).read_text(encoding="utf-8")

    require(
        markdown == render_educational_markdown(draft),
        "Educational Markdown differs from saved draft.",
    )

    require(
        draft["scientific_scope"] == "general_theory",
        "Unsupported scientific scope.",
    )

    require(
        draft["editorial_status"] == "draft"
        and draft["scientifically_verified"] is False
        and draft["educational_content_approved"] is False,
        "Invalid scientific approval status.",
    )

    return {
        "draft_id": canonical_fingerprint(draft),
        "lesson_plan_sha256": canonical_fingerprint(plan),
        "evidence_sha256": canonical_fingerprint(evidence),
        "chapter": draft,
    }


def attach_local_educational_draft(
    book,
    draft_directory,
    evidence_directory,
):

    require(
        not book["review_required"],
        "Scientific book requires classification review.",
    )

    record = validate_local_draft(
        draft_directory,
        evidence_directory,
    )

    draft = record["chapter"]

    topic_key = draft["topic_key"]

    require(
        topic_key in book["topics"],
        "Educational topic is not included in this book.",
    )

    result = deepcopy(book)

    topic = result["topics"][topic_key]

    drafts = topic.setdefault(
        "research_based_educational_drafts",
        [],
    )

    existing = [
        item for item in drafts
        if item["draft_id"] == record["draft_id"]
    ]

    if existing:

        require(
            len(existing) == 1
            and existing[0] == record,
            "Conflicting educational draft identity.",
        )

    else:

        drafts.append(record)

    all_drafts = [
        item
        for topic in result["topics"].values()
        for item in topic.get(
            "research_based_educational_drafts",
            [],
        )
    ]

    result["educational_integration"] = {

        "integration_version": INTEGRATION_VERSION,

        "draft_count": len(all_drafts),

        "topics_with_educational_drafts": sum(
            bool(
                topic.get(
                    "research_based_educational_drafts"
                )
            )
            for topic in result["topics"].values()
        ),

        "approved_draft_count": 0,

        "scientifically_verified": False,

        "network_requests_performed": 0,

        "ai_requests_performed": 0,
    }

    return result
