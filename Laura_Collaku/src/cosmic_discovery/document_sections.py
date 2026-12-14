"""Scientific document section recognition and organization."""

import re
import unicodedata

from collections import Counter


SECTION_RECOGNITION_VERSION = "1.0.0"


# ============================================================
# SCIENTIFIC SECTION VOCABULARY
# ============================================================


SECTION_HEADINGS = {

    "abstract": "abstract",

    "summary": "summary",

    "introduction": "introduction",

    "background": "background",

    "theoretical background": "theoretical_background",

    "theory": "theoretical_background",

    "methods": "methodology",

    "methodology": "methodology",

    "materials and methods": "methodology",

    "observations": "observations",

    "observations and data reduction": "data_reduction",

    "data analysis": "data_analysis",

    "polarization analysis": "data_analysis",

    "statistical analysis": "statistical_analysis",

    "numerical simulations": "computational_methods",

    "model simulations": "computational_methods",

    "comparisons with model simulations":
        "model_comparison",

    "results": "results",

    "discussion": "discussion",

    "results and discussion": "results_and_discussion",

    "conclusion": "conclusions",

    "conclusions": "conclusions",

    "summary and conclusions": "conclusions",

    "data availability": "data_availability",

    "code availability": "code_availability",

    "acknowledgments": "acknowledgments",

    "acknowledgements": "acknowledgments",

    "author contributions": "author_contributions",

    "competing interests": "competing_interests",

    "references": "references",

    "bibliography": "references",

    "additional references for the methods section":
        "references",

    "supplementary materials": "supplementary_materials",

    "supplementary materials for":
        "supplementary_materials",

    "supplementary information":
        "supplementary_materials",

    "appendix": "appendix",

}


# ============================================================
# HEADING NORMALIZATION
# ============================================================


def normalize_heading(text):
    """Normalize a heading without changing its original text."""

    normalized = unicodedata.normalize(
        "NFKC",
        text
    ).casefold()

    normalized = " ".join(
        normalized.split()
    )

    # Remove conventional section numbering.

    normalized = re.sub(

        r"^\d+(?:\.\d+)*[.)]?\s+",

        "",

        normalized,

    )

    return normalized.rstrip(":").strip()


def recognize_heading(text):
    """Recognize exact headings, not arbitrary keyword mentions."""

    normalized = normalize_heading(text)

    return SECTION_HEADINGS.get(normalized)


# ============================================================
# INLINE SECTION HEADING RECOGNITION
# ============================================================


def recognize_inline_heading(text):
    """Recognize selected labels followed by same-line content."""

    match = re.match(

        r"^\s*(data availability|code availability)"
        r"\s*:\s*(\S.*)$",

        text,

        flags=re.IGNORECASE,

    )

    if match is None:

        return None

    heading = match.group(1)

    return {

        "heading": heading,

        "section_type": recognize_heading(heading),

        "inline_content": match.group(2),

    }


# ============================================================
# TYPOGRAPHIC HEADING CANDIDATES
# ============================================================


def assess_line_typography(line, characters):
    """Inspect glyphs spatially associated with an extracted line."""

    x0, top, x1, bottom = line["bbox"]

    matching = []

    for character in characters:

        if not character["text"].strip():

            continue

        cx0, ct, cx1, cb = character["bbox"]

        center_x = (cx0 + cx1) / 2

        center_y = (ct + cb) / 2

        if (
            x0 <= center_x <= x1
            and top <= center_y <= bottom
        ):

            matching.append(character)

    bold_count = sum(

        "bold" in (
            character.get("font_name") or ""
        ).casefold()

        for character in matching

    )

    return {

        "associated_character_count": len(matching),

        "bold_fraction": (

            bold_count / len(matching)

            if matching else 0.0

        ),

    }


def is_unrecognized_heading_candidate(
    line,
    typography
):
    """Flag plausible headings without accepting them automatically."""

    text = line["text"].strip()

    if not text:

        return False

    if not 1 <= len(text.split()) <= 14:

        return False

    if typography["bold_fraction"] < 0.80:

        return False

    if not any(
        character.isalpha()
        for character in text
    ):

        return False

    if text.endswith((".", "?", "!")):

        return False

    if re.match(

        r"^(?:supplementary\s+)?"
        r"(?:fig(?:ure)?\.?|table)\s+\d+",

        text,

        flags=re.IGNORECASE,

    ):

        return False

    return True


# ============================================================
# PRECISE SCIENTIFIC SOURCE LOCATORS
# ============================================================


def make_line_locator(line):

    return {

        "page_number": line["page_number"],

        "line_number": line["line_number"],

        "bbox": list(line["bbox"]),

        "source_word_indices": [

            word["source_word_index"]

            for word in line["words"]

        ],

    }


# ============================================================
# SECTION RECORD CONSTRUCTION
# ============================================================


def create_section(
    section_id,
    section_type,
    heading,
    document_part,
    locator=None
):

    return {

        "section_id": section_id,

        "section_type": section_type,

        "heading": heading,

        "heading_locator": locator,

        "document_part": document_part,

        "lines": [],

        "recognition_status": (

            "unclassified"

            if section_type == "unclassified"

            else "recognized_heading_candidate"

        ),

        "scientifically_verified": False,

    }


# ============================================================
# COMPLETE SCIENTIFIC SECTION RECOGNITION
# ============================================================


def recognize_document_sections(
    layout,
    original_report
):
    """Organize scientific lines using conservative heading rules."""

    if layout["source"] != original_report["source"]:

        raise ValueError(
            "Scientific document source mismatch."
        )

    original_pages = {

        page["page_number"]: page

        for page in original_report["pages"]

    }

    layout_pages = [

        page["page_number"]

        for page in layout["pages"]

    ]

    if (
        len(original_pages) != len(original_report["pages"])
        or layout_pages != sorted(original_pages)
    ):

        raise ValueError(
            "Inconsistent scientific page inventory."
        )

    sections = []

    unknown_headings = []

    document_part = "main_manuscript"

    current = create_section(

        1,

        "unclassified",

        None,

        document_part,

    )

    sections.append(current)

    for page in layout["pages"]:

        page_number = page["page_number"]

        original_page = original_pages[page_number]

        characters = original_page["characters"]

        layout_type = page["layout_assessment"][
            "layout_type"
        ]

        complex_layout = (
            layout_type == "possible_multicolumn_or_tabular"
        )

        for line in page["lines"]:

            text = line["text"].strip()

            locator = make_line_locator(line)

            section_type = None

            inline = None

            # Avoid making authoritative section decisions
            # on potentially ambiguous multicolumn pages.

            if not complex_layout:

                section_type = recognize_heading(text)

                if section_type is None:

                    inline = recognize_inline_heading(text)

                    if inline is not None:

                        section_type = inline["section_type"]

            if section_type is not None:

                if section_type == "supplementary_materials":

                    document_part = "supplementary_materials"

                elif section_type == "appendix":

                    document_part = "appendix"

                heading = (

                    inline["heading"]

                    if inline is not None

                    else text

                )

                current = create_section(

                    len(sections) + 1,

                    section_type,

                    heading,

                    document_part,

                    locator,

                )

                sections.append(current)

            else:

                typography = assess_line_typography(

                    line,

                    characters,

                )

                if is_unrecognized_heading_candidate(

                    line,

                    typography,

                ):

                    unknown_headings.append({

                        "text": text,

                        "document_part": document_part,

                        "current_section_id":
                            current["section_id"],

                        "locator": locator,

                        "typography": typography,

                        "recognition_status":
                            "requires_review",

                    })

            # Every original line is preserved exactly once,
            # including heading lines and page numbers.

            current["lines"].append({

                "text": line["text"],

                "locator": locator,

                "line_role": (

                    "inline_heading_and_content"

                    if inline is not None

                    else "heading"

                    if section_type is not None

                    else "unclassified_line"

                ),

                "inline_content": (

                    inline["inline_content"]

                    if inline is not None

                    else None

                ),

                "layout_review_required":
                    complex_layout,

            })

    sections = [
        section
        for section in sections
        if section["lines"]
    ]

    for section in sections:

        section["line_count"] = len(
            section["lines"]
        )

        section["start_page"] = section["lines"][0][
            "locator"
        ]["page_number"]

        section["end_page"] = section["lines"][-1][
            "locator"
        ]["page_number"]

    original_locators = [

        (line["page_number"], line["line_number"])

        for page in layout["pages"]

        for line in page["lines"]

    ]

    organized_locators = [

        (

            line["locator"]["page_number"],

            line["locator"]["line_number"],

        )

        for section in sections

        for line in section["lines"]

    ]

    if organized_locators != original_locators:

        raise ValueError(
            "Section recognition lost or reordered source lines."
        )

    return {

        "section_recognition_version":
            SECTION_RECOGNITION_VERSION,

        "source": dict(layout["source"]),

        "source_layout_version":
            layout["layout_version"],

        "summary": {

            "section_count": len(sections),

            "recognized_heading_count": sum(

                section["section_type"] != "unclassified"

                for section in sections

            ),

            "unrecognized_heading_candidate_count":
                len(unknown_headings),

            "preserved_line_count":
                len(organized_locators),

            "section_type_distribution": dict(

                Counter(

                    section["section_type"]

                    for section in sections

                )

            ),

        },

        "sections": sections,

        "unrecognized_heading_candidates":
            unknown_headings,

        "section_boundaries_verified": False,

        "reading_order_verified": False,

        "scientifically_verified": False,

    }

