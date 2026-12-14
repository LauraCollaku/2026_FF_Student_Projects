"""Prepare bounded, source-grounded educational synthesis inputs."""

import json

from copy import deepcopy

from .document_latex import load_latex_sources


PACKET_VERSION = "1.0.0"


class SynthesisPacketError(RuntimeError):
    """Invalid scientific synthesis evidence."""


def require(condition, message):

    if not condition:
        raise SynthesisPacketError(message)


def line_number(text, offset):

    return text.count("\n", 0, offset) + 1


def build_synthesis_packet(
    evidence,
    selections,
    *,
    max_characters=30000,
):

    publications = {
        item["publication_identifier"]: item
        for item in evidence["publications"]
    }

    index = {}

    for publication in publications.values():

        for field in ("headings", "mathematical_evidence"):

            for item in publication[field]:

                identity = item["evidence_id"]

                require(
                    identity not in index,
                    "Duplicate scientific evidence identity.",
                )

                index[identity] = (field, item)

    selected_ids = [
        item["evidence_id"] for item in selections
    ]

    require(
        len(selected_ids) == len(set(selected_ids)),
        "Duplicate evidence selection.",
    )

    source_cache = {}
    passages = []

    for selection in selections:

        identity = selection["evidence_id"]

        require(
            identity in index,
            f"Unknown evidence: {identity}",
        )

        kind, item = index[identity]

        identifier = item["publication_identifier"]

        publication = publications[identifier]

        if identifier not in source_cache:

            source_cache[identifier] = load_latex_sources(
                identifier
            )

        manifest, files = source_cache[identifier]

        require(
            manifest["sha256"]
            == publication["source"]["archive_sha256"],
            "Scientific archive fingerprint mismatch.",
        )

        filename = item["source_file"]

        raw = files[filename]

        starts = [0]

        starts.extend(
            i + 1
            for i, character in enumerate(raw)
            if character == "\n"
        )

        line = item["start_line"]

        require(
            1 <= line <= len(starts),
            "Invalid source line.",
        )

        start = starts[line - 1]

        record = {

            "evidence_id": identity,

            "publication_identifier": identifier,

            "source_file": filename,

            "archive_sha256": manifest["sha256"],

            "educational_purpose": selection["purpose"],

            "scientifically_verified": False,

            "review_required": True,
        }

        if kind == "mathematical_evidence":

            require(
                item["quality_assessment"]["status"]
                == "candidate_available_for_review",
                f"Quarantined expression: {identity}",
            )

            original = item["original_latex"]

            position = raw.find(original, start)

            require(
                position >= 0
                and line_number(raw, position) == line,
                "Original mathematical source mismatch.",
            )

            end = position + len(original)

            require(
                line_number(raw, end) == item["end_line"],
                "Mathematical source ending mismatch.",
            )

            excerpt_start = max(start - 500, 0)
            excerpt_end = min(end + 650, len(raw))

            expansion = item.get("static_macro_expansion")

            expanded = None

            if (
                expansion
                and not expansion["expansion_issues"]
                and not expansion["remaining_custom_macros"]
            ):

                expanded = expansion["expanded_latex"]

            record.update({

                "evidence_type": "mathematical_expression",

                "section": item["scientific_section"],

                "equation_start_line": line,

                "equation_end_line": item["end_line"],

                "original_latex": original,

                "expanded_latex_candidate": expanded,
            })

        else:

            excerpt_start = start

            following_lines = [

                heading["start_line"]

                for heading in publication["headings"]

                if heading["source_file"] == filename

                and heading["start_line"] > line
            ]

            boundary = (

                starts[min(following_lines) - 1]

                if following_lines

                else len(raw)
            )

            excerpt_end = min(start + 1600, boundary)

            record.update({

                "evidence_type": "scientific_section_passage",

                "section": item["title_latex"],
            })

        record.update({

            "excerpt_start_line":
                line_number(raw, excerpt_start),

            "excerpt_end_line":
                line_number(raw, excerpt_end),

            "source_excerpt":
                raw[excerpt_start:excerpt_end],
        })

        passages.append(record)

    packet = {

        "packet_version": PACKET_VERSION,

        "topic_key": evidence["topic_key"],

        "passages": passages,

        "publication_count": len({

            item["publication_identifier"]
            for item in passages
        }),

        "evidence_count": len(passages),

        "scientific_policy": {

            "source_excerpts_are_unreviewed": True,

            "quarantined_equations_excluded": True,

            "invented_references_prohibited": True,

            "unsupported_measurements_prohibited": True,

            "general_theory_and_object_measurements_separated":
                True,

            "educational_content_requires_review": True,
        },

        "scientifically_verified": False,

        "network_requests_performed": 0,

        "ai_requests_performed": 0,
    }

    serialized = json.dumps(
        packet,
        ensure_ascii=False,
        allow_nan=False,
    )

    require(
        len(serialized) <= max_characters,
        "Scientific synthesis context exceeds size budget.",
    )

    return packet
