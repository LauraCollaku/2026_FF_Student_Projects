"""Scientific paragraph reconstruction and source preservation."""

import re

from collections import Counter, defaultdict
from statistics import median


PARAGRAPH_VERSION = "1.0.0"


# ============================================================
# SCIENTIFIC TEXT BLOCK CLASSIFICATION
# ============================================================


CAPTION_PATTERN = re.compile(

    r"^(?:(supplementary|extended data)\s+)?"
    r"(figure|fig\.?|table)\s+"
    r"([A-Z]?\d+[A-Za-z]?)"
    r"\s*[.:]",

    flags=re.IGNORECASE,

)


REFERENCE_PATTERN = re.compile(
    r"^\s*(?:\d+[.)]|\[\d+\])\s+"
)


def recognize_caption(text):

    match = CAPTION_PATTERN.match(
        text.strip()
    )

    if match is None:

        return None

    prefix, kind, number = match.groups()

    return {

        "caption_type": (

            "table_caption"

            if kind.casefold() == "table"

            else "figure_caption"

        ),

        "caption_number": number,

        "caption_namespace": (

            prefix.casefold().replace(" ", "_")

            if prefix

            else "main"

        ),

    }


def classify_line(line, section_type):

    if line["line_role"] == "heading":

        return "section_heading"

    if line["line_role"] == (
        "inline_heading_and_content"
    ):

        return "inline_section_content"

    if line["layout_review_required"]:

        return "ambiguous_layout"

    text = line["text"].strip()

    caption = recognize_caption(text)

    if caption is not None:

        return caption["caption_type"]

    if re.fullmatch(r"\d+", text):

        # Potential page number, equation number or table value.
        # Preserve it rather than silently deleting it.

        return "standalone_numeric"

    if section_type == "references":

        if REFERENCE_PATTERN.match(text):

            return "reference_entry"

        return "reference_continuation"

    return "paragraph_candidate"


# ============================================================
# SPATIAL PARAGRAPH ANALYSIS
# ============================================================


def estimate_page_line_heights(sections):

    heights = defaultdict(list)

    for section in sections:

        for line in section["lines"]:

            locator = line["locator"]

            bbox = locator["bbox"]

            height = bbox[3] - bbox[1]

            if height > 0:

                heights[
                    locator["page_number"]
                ].append(height)

    return {

        page: median(values)

        for page, values in heights.items()

    }


def calculate_vertical_gap(previous, current):

    return (

        current["locator"]["bbox"][1]

        - previous["locator"]["bbox"][3]

    )


def starts_new_block(
    previous,
    current,
    previous_type,
    current_type,
    typical_height
):

    previous_locator = previous["locator"]

    current_locator = current["locator"]

    # Never infer continuity across a page boundary.

    if (
        previous_locator["page_number"]
        != current_locator["page_number"]
    ):

        return True

    isolated_types = {

        "section_heading",

        "inline_section_content",

        "standalone_numeric",

        "ambiguous_layout",

    }

    if (
        previous_type in isolated_types
        or current_type in isolated_types
    ):

        return True

    if current_type in (

        "figure_caption",

        "table_caption",

        "reference_entry",

    ):

        return True

    gap = calculate_vertical_gap(
        previous,
        current
    )

    if gap > max(5.0, typical_height * 0.75):

        return True

    compatible = {

        "paragraph_candidate": {
            "paragraph_candidate",
        },

        "figure_caption": {
            "paragraph_candidate",
            "reference_continuation",
        },

        "table_caption": {
            "paragraph_candidate",
            "reference_continuation",
        },

        "reference_entry": {
            "reference_continuation",
        },

        "reference_continuation": {
            "reference_continuation",
        },

    }

    return current_type not in compatible.get(
        previous_type,
        set()
    )


# ============================================================
# PRECISE SCIENTIFIC TEXT BLOCKS
# ============================================================


def build_text_block(
    block_id,
    section,
    block_type,
    lines
):

    locators = [

        line["locator"]

        for line in lines

    ]

    boxes = [

        locator["bbox"]

        for locator in locators

    ]

    bbox = [

        min(box[0] for box in boxes),

        min(box[1] for box in boxes),

        max(box[2] for box in boxes),

        max(box[3] for box in boxes),

    ]

    text = "\n".join(

        line["text"]

        for line in lines

    )

    caption = recognize_caption(
        lines[0]["text"]
    )

    return {

        "block_id": block_id,

        "block_type": block_type,

        "section_id": section["section_id"],

        "section_type": section["section_type"],

        "section_heading": section["heading"],

        "document_part": section["document_part"],

        "page_number":
            locators[0]["page_number"],

        "bbox": bbox,

        "line_count": len(lines),

        "source_line_locators": locators,

        "source_lines": list(lines),

        "text": text,

        "caption": caption,

        "layout_review_required": any(

            line["layout_review_required"]

            for line in lines

        ),

        "paragraph_boundary_verified": False,

        "scientifically_verified": False,

    }


# ============================================================
# COMPLETE SCIENTIFIC PARAGRAPH RECONSTRUCTION
# ============================================================


def reconstruct_scientific_paragraphs(section_report):

    sections = section_report["sections"]

    heights = estimate_page_line_heights(
        sections
    )

    blocks = []

    for section in sections:

        pending = []

        pending_type = None

        for line in section["lines"]:

            line_type = classify_line(

                line,

                section["section_type"],

            )

            page_number = line["locator"][
                "page_number"
            ]

            if pending and starts_new_block(

                pending[-1],

                line,

                pending_type,

                line_type,

                heights.get(page_number, 12.0),

            ):

                blocks.append(

                    build_text_block(

                        len(blocks) + 1,

                        section,

                        pending_type,

                        pending,

                    )

                )

                pending = []

                pending_type = None

            if not pending:

                pending_type = line_type

            pending.append(line)

        if pending:

            blocks.append(

                build_text_block(

                    len(blocks) + 1,

                    section,

                    pending_type,

                    pending,

                )

            )

    # Verify exact source-line preservation.

    original_lines = [

        line

        for section in sections

        for line in section["lines"]

    ]

    reconstructed_lines = [

        line

        for block in blocks

        for line in block["source_lines"]

    ]

    if original_lines != reconstructed_lines:

        raise ValueError(
            "Paragraph reconstruction changed source lines."
        )

    identities = [

        (

            line["locator"]["page_number"],

            line["locator"]["line_number"],

        )

        for line in reconstructed_lines

    ]

    if len(set(identities)) != len(identities):

        raise ValueError(
            "Duplicate source line identity."
        )

    distribution = Counter(

        block["block_type"]

        for block in blocks

    )

    return {

        "paragraph_version": PARAGRAPH_VERSION,

        "source": dict(section_report["source"]),

        "source_section_recognition_version":

            section_report["section_recognition_version"],

        "summary": {

            "block_count": len(blocks),

            "preserved_line_count":
                len(reconstructed_lines),

            "block_type_distribution":
                dict(distribution),

            "paragraph_candidate_count":
                distribution["paragraph_candidate"],

            "figure_caption_candidate_count":
                distribution["figure_caption"],

            "table_caption_candidate_count":
                distribution["table_caption"],

            "reference_entry_candidate_count":
                distribution["reference_entry"],

            "layout_review_block_count": sum(

                block["layout_review_required"]

                for block in blocks

            ),

        },

        "blocks": blocks,

        "reading_order_verified": False,

        "paragraph_boundaries_verified": False,

        "scientifically_verified": False,

    }

