"""Integrate comprehensive educational drafts into scientific books."""

import json
import re

from copy import deepcopy
from pathlib import Path
from hashlib import sha256

from .educational_book_integration import (
    canonical_fingerprint,
)


INTEGRATION_VERSION = "1.0.0"


class ComprehensiveIntegrationError(RuntimeError):
    """Invalid comprehensive educational chapter."""


def require(condition, message):

    if not condition:
        raise ComprehensiveIntegrationError(message)


def validate_comprehensive_draft(
    chapter_directory,
    packet_path,
):

    directory = Path(chapter_directory)

    chapter = json.loads(
        (directory / "chapter.json").read_text(
            encoding="utf-8"
        )
    )

    packet_bytes = Path(packet_path).read_bytes()

    packet = json.loads(packet_bytes)

    require(
        chapter["input_packet_sha256"]
        == sha256(packet_bytes).hexdigest(),
        "Scientific synthesis packet mismatch.",
    )

    require(
        chapter["topic_key"] == packet["topic_key"],
        "Scientific topic mismatch.",
    )

    require(
        chapter["scientific_scope"] == "general_theory",
        "Unsupported scientific scope.",
    )

    require(
        chapter["editorial_status"] == "draft"
        and chapter["scientifically_verified"] is False
        and chapter["educational_content_approved"] is False
        and chapter["review_required"] is True,
        "Invalid scientific approval status.",
    )

    # Validate evidence identities.

    passages = {

        item["evidence_id"]: item

        for item in packet["passages"]
    }

    require(
        len(passages) == len(packet["passages"]),
        "Duplicate packet evidence.",
    )

    records = {

        item["evidence_id"]: item

        for item in chapter["scientific_evidence"]
    }

    require(
        len(records) == len(chapter["scientific_evidence"]),
        "Duplicate chapter evidence.",
    )

    require(
        set(records) == set(passages),
        "Chapter and packet evidence inventories differ.",
    )

    # Verify the original scientific provenance.

    for identity, record in records.items():

        passage = passages[identity]

        for field in (
            "publication_identifier",
            "source_file",
            "archive_sha256",
            "educational_purpose",
        ):

            require(
                record[field] == passage[field],
                f"Evidence provenance mismatch: {field}",
            )

        require(
            record["source_start_line"]
            == passage["excerpt_start_line"]
            and record["source_end_line"]
            == passage["excerpt_end_line"],
            "Evidence source location mismatch.",
        )

        if passage["evidence_type"] == "mathematical_expression":

            for field in (
                "original_latex",
                "expanded_latex_candidate",
                "equation_start_line",
                "equation_end_line",
            ):

                require(
                    record[field] == passage[field],
                    "Mathematical evidence mismatch.",
                )

        require(
            record["scientifically_verified"] is False,
            "Unexpected scientific approval.",
        )

    # Validate educational section references.

    referenced_evidence = set()

    for section in chapter["sections"]:

        require(
            section["editorial_status"] == "draft"
            and section["scientifically_verified"] is False,
            "Invalid educational section status.",
        )

        for identity in section["evidence_ids"]:

            require(
                identity in records,
                f"Unknown scientific evidence: {identity}",
            )

            referenced_evidence.add(identity)

        for identity in (
            section["supplementary_references"]
            + section["external_abstract_references"]
        ):

            require(
                identity in chapter["references"],
                f"Unknown scientific reference: {identity}",
            )

    require(
        referenced_evidence == set(records),
        "Unused scientific evidence records.",
    )

    # Validate chapter statistics.

    summary = chapter["summary"]

    expected = {

        "educational_section_count":
            len(chapter["sections"]),

        "scientific_evidence_count":
            len(chapter["scientific_evidence"]),

        "worked_example_count":
            len(chapter["worked_examples"]),

        "exercise_count":
            len(chapter["exercises"]),

        "visualization_count":
            len(chapter["visualizations"]),

        "scientific_publication_count":
            len({
                item["publication_identifier"]
                for item in records.values()
            }),

        "approved_scientific_sections": 0,
    }

    for key, value in expected.items():

        require(
            summary[key] == value,
            f"Chapter summary mismatch: {key}",
        )

    # Register local educational assets.

    assets = []

    for visualization in chapter["visualizations"]:

        filename = visualization["filename"]

        require(
            bool(re.fullmatch(
                r"[A-Za-z0-9_-]+\.png",
                filename,
            )),
            "Invalid visualization filename.",
        )

        if "evidence_id" in visualization:

            require(
                visualization["evidence_id"] in records,
                "Invalid visualization evidence.",
            )

        if "scientific_reference" in visualization:

            require(
                visualization["scientific_reference"]
                in chapter["references"],
                "Invalid visualization reference.",
            )

        content = (directory / filename).read_bytes()

        require(
            content.startswith(b"\x89PNG\r\n\x1a\n"),
            "Invalid PNG visualization signature.",
        )

        assets.append({

            "filename": filename,

            "sha256": sha256(content).hexdigest(),

            "byte_count": len(content),

            "visualization_type": visualization["type"],
        })

    require(
        len({asset["filename"] for asset in assets})
        == len(assets),
        "Duplicate educational assets.",
    )

    markdown = (
        directory / "chapter.md"
    ).read_bytes()

    record = {

        "chapter": chapter,

        "markdown_sha256":
            sha256(markdown).hexdigest(),

        "assets": assets,
    }

    draft_id = canonical_fingerprint(record)

    record["draft_id"] = draft_id

    for asset in assets:

        asset["relative_path"] = (
            f"assets/{draft_id}/{asset['filename']}"
        )

    return record


def attach_comprehensive_draft(
    book,
    chapter_directory,
    packet_path,
):

    require(
        not book["review_required"],
        "Scientific classification requires review.",
    )

    record = validate_comprehensive_draft(
        chapter_directory,
        packet_path,
    )

    topic_key = record["chapter"]["topic_key"]

    require(
        topic_key in book["topics"],
        "Scientific topic is not included in this book.",
    )

    result = deepcopy(book)

    topic = result["topics"][topic_key]

    drafts = topic.setdefault(
        "comprehensive_educational_drafts",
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
            "Conflicting educational draft.",
        )

    else:

        drafts.append(record)

    all_drafts = [

        item

        for topic in result["topics"].values()

        for item in topic.get(
            "comprehensive_educational_drafts",
            [],
        )
    ]

    result["comprehensive_educational_integration"] = {

        "integration_version": INTEGRATION_VERSION,

        "comprehensive_draft_count": len(all_drafts),

        "educational_section_count": sum(
            len(item["chapter"]["sections"])
            for item in all_drafts
        ),

        "worked_example_count": sum(
            len(item["chapter"]["worked_examples"])
            for item in all_drafts
        ),

        "exercise_count": sum(
            len(item["chapter"]["exercises"])
            for item in all_drafts
        ),

        "visualization_count": sum(
            len(item["assets"])
            for item in all_drafts
        ),

        "approved_draft_count": 0,

        "scientifically_verified": False,

        "network_requests_performed": 0,

        "ai_requests_performed": 0,
    }

    return result
