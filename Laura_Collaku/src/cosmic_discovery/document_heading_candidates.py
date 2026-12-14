"""Spatial scientific heading candidate detection."""

import re
import unicodedata

from copy import deepcopy
from collections import Counter

from .document_sections import SECTION_HEADINGS


HEADING_CANDIDATE_VERSION = "1.0.0"


def is_bold_font(font_name):

    name = str(font_name).casefold()

    return any(
        marker in name
        for marker in (
            "bold",
            "cmbx",
            "lmbx",
            "timesbd",
            "demi",
            "heavy",
            "semibold",
            "nimbusromno9l-medi",
        )
    )


def compact_text(text):

    normalized = unicodedata.normalize("NFKC", text)

    return "".join(normalized.casefold().split())


def classify_heading(text):

    text = unicodedata.normalize("NFKC", text).strip()

    if not text:
        return None

    numbered = re.match(
        r"^(\d+(?:\.\d+)*[.)]?)\s*(?=[A-Za-z])",
        text,
    )

    number = None
    title = text

    if numbered:

        number = numbered.group(1)
        title = text[numbered.end():].strip()

    known = {
        compact_text(heading): section_type
        for heading, section_type
        in SECTION_HEADINGS.items()
    }

    normalized = compact_text(title.rstrip(":"))

    if normalized in known:

        return {
            "section_type_candidate": known[normalized],
            "section_number": number,
            "recognition_method": "known_heading",
        }

    if re.match(
        r"^APPENDIX\s*[A-Z](?:\b|$)",
        text,
    ):

        return {
            "section_type_candidate": "appendix",
            "section_number": None,
            "recognition_method": "appendix_heading",
        }

    letters = [
        character
        for character in title
        if character.isalpha()
    ]

    if (
        number is not None
        and len(letters) >= 4
        and title.isupper()
        and len(title) <= 180
        and not title.endswith((".", "?", "!"))
    ):

        return {
            "section_type_candidate": "unclassified",
            "section_number": number,
            "recognition_method": "numbered_uppercase_heading",
        }

    return None


def vertical_center(glyph):

    bbox = glyph["bbox"]

    return (bbox[1] + bbox[3]) / 2


def group_spatial_rows(glyphs):

    rows = []

    for glyph in sorted(glyphs, key=vertical_center):

        center = vertical_center(glyph)

        tolerance = max(
            1.5,
            0.25 * glyph["font_size"],
        )

        if (
            rows
            and abs(center - rows[-1]["center"]) <= tolerance
        ):

            rows[-1]["glyphs"].append(glyph)

        else:

            rows.append({
                "center": center,
                "glyphs": [glyph],
            })

    return rows


def split_spatial_segments(glyphs):

    segments = []

    ordered = sorted(
        glyphs,
        key=lambda item: item["bbox"][0],
    )

    for glyph in ordered:

        if not segments:

            segments.append([glyph])
            continue

        previous = segments[-1][-1]

        gap = (
            glyph["bbox"][0]
            - previous["bbox"][2]
        )

        threshold = max(
            12.0,
            1.8 * previous["font_size"],
        )

        if gap > threshold:

            segments.append([glyph])

        else:

            segments[-1].append(glyph)

    return segments


def reconstruct_heading_text(glyphs):

    parts = []

    previous = None

    for glyph in glyphs:

        if previous is not None:

            gap = (
                glyph["bbox"][0]
                - previous["bbox"][2]
            )

            if gap > max(
                0.7,
                0.20 * previous["font_size"],
            ):

                parts.append(" ")

        parts.append(glyph["text"])

        previous = glyph

    return "".join(parts).strip()


def bounding_box(glyphs):

    return [
        min(g["bbox"][0] for g in glyphs),
        min(g["bbox"][1] for g in glyphs),
        max(g["bbox"][2] for g in glyphs),
        max(g["bbox"][3] for g in glyphs),
    ]


def detect_page_heading_candidates(page):

    bold_glyphs = []

    for index, character in enumerate(
        page["characters"]
    ):

        if not character["text"].strip():
            continue

        if not is_bold_font(character["font_name"]):
            continue

        bold_glyphs.append({
            **character,
            "source_character_index": index,
        })

    candidates = []

    for row in group_spatial_rows(bold_glyphs):

        for segment in split_spatial_segments(
            row["glyphs"]
        ):

            text = reconstruct_heading_text(segment)

            classification = classify_heading(text)

            if classification is None:
                continue

            candidates.append({
                "page_number": page["page_number"],
                "text": text,
                "bbox": bounding_box(segment),

                "source_character_indices": [
                    glyph["source_character_index"]
                    for glyph in segment
                ],

                **classification,

                "review_required": True,
                "section_boundary_verified": False,
                "scientifically_verified": False,
            })

    return candidates


def detect_document_heading_candidates(original):

    candidates = []

    for page in original["pages"]:

        candidates.extend(
            detect_page_heading_candidates(page)
        )

    candidates.sort(
        key=lambda item: (
            item["page_number"],
            item["bbox"][1],
            item["bbox"][0],
        )
    )

    for index, candidate in enumerate(
        candidates,
        start=1,
    ):

        candidate["heading_candidate_id"] = index

    return {
        "heading_candidate_version":
            HEADING_CANDIDATE_VERSION,

        "source": deepcopy(original["source"]),

        "summary": {
            "page_count": len(original["pages"]),
            "heading_candidate_count": len(candidates),

            "section_type_distribution": dict(Counter(
                item["section_type_candidate"]
                for item in candidates
            )),
        },

        "heading_candidates": candidates,

        "reading_order_verified": False,
        "section_boundaries_verified": False,
        "scientifically_verified": False,
        "review_required": True,
    }
