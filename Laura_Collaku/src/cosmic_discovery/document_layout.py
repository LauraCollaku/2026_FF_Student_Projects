"""Spatial reconstruction of scientific document text lines."""

import unicodedata

from statistics import median


LAYOUT_VERSION = "1.0.0"


def bounding_box(elements):

    return [

        min(item["bbox"][0] for item in elements),

        min(item["bbox"][1] for item in elements),

        max(item["bbox"][2] for item in elements),

        max(item["bbox"][3] for item in elements),

    ]


def vertical_center(word):

    return (
        word["bbox"][1] + word["bbox"][3]
    ) / 2


# ============================================================
# SPATIAL LINE RECONSTRUCTION
# ============================================================


def reconstruct_text_lines(page):

    words = [

        {

            "source_word_index": index,

            "text": word["text"],

            "bbox": list(word["bbox"]),

        }

        for index, word in enumerate(page["words"])

    ]

    if not words:

        return []

    heights = [

        word["bbox"][3] - word["bbox"][1]

        for word in words

        if word["bbox"][3] > word["bbox"][1]

    ]

    typical_height = median(heights) if heights else 12.0

    tolerance = max(
        1.0,
        min(3.5, typical_height * 0.30)
    )

    ordered = sorted(

        words,

        key=lambda word: (

            vertical_center(word),

            word["bbox"][0],

            word["source_word_index"],

        )

    )

    clusters = []

    for word in ordered:

        center = vertical_center(word)

        if (
            clusters
            and abs(center - clusters[-1]["anchor"])
                <= tolerance
        ):

            clusters[-1]["words"].append(word)

        else:

            clusters.append({

                "anchor": center,

                "words": [word],

            })

    lines = []

    for number, cluster in enumerate(
        clusters,
        start=1
    ):

        members = sorted(

            cluster["words"],

            key=lambda word: (

                word["bbox"][0],

                word["source_word_index"],

            )

        )

        segments = split_horizontal_segments(
            members,
            gap_threshold=max(
                18.0,
                2.5 * typical_height
            )
        )

        lines.append({

            "line_number": number,

            "page_number": page["page_number"],

            "bbox": bounding_box(members),

            "text": " ".join(
                word["text"]
                for word in members
            ),

            "words": members,

            "segments": segments,

            "reading_order_verified": False,

        })

    return lines


# ============================================================
# HORIZONTAL TEXT SEGMENTS
# ============================================================


def split_horizontal_segments(words, gap_threshold):

    if not words:

        return []

    segments = [[words[0]]]

    right_edge = words[0]["bbox"][2]

    for word in words[1:]:

        gap = word["bbox"][0] - right_edge

        if gap > gap_threshold:

            segments.append([word])

            right_edge = word["bbox"][2]

        else:

            segments[-1].append(word)

            right_edge = max(
                right_edge,
                word["bbox"][2]
            )

    return [

        {

            "text": " ".join(
                word["text"]
                for word in segment
            ),

            "bbox": bounding_box(segment),

            "source_word_indices": [

                word["source_word_index"]

                for word in segment

            ],

        }

        for segment in segments

    ]


# ============================================================
# CONSERVATIVE PAGE LAYOUT ASSESSMENT
# ============================================================


def assess_page_layout(page, lines):

    if not lines:

        return {

            "layout_type": "no_text_layer",

            "central_gap_line_count": 0,

            "substantial_line_count": 0,

            "reading_order_verified": False,

        }

    midpoint = (
        page["page_bbox"][0]
        + page["page_bbox"][2]
    ) / 2

    central_gap_lines = 0

    substantial_lines = 0

    for line in lines:

        words = line["words"]

        if len(words) < 6:

            continue

        substantial_lines += 1

        segments = line["segments"]

        for left, right in zip(
            segments,
            segments[1:]
        ):

            if (
                left["bbox"][2] < midpoint
                and right["bbox"][0] > midpoint
                and len(left["source_word_indices"]) >= 2
                and len(right["source_word_indices"]) >= 2
            ):

                central_gap_lines += 1

                break

    if substantial_lines < 5:

        layout = "sparse_or_graphical_candidate"

    elif (
        central_gap_lines >= 5
        and central_gap_lines / substantial_lines >= 0.6
    ):

        layout = "possible_multicolumn_or_tabular"

    else:

        layout = "single_column_candidate"

    return {

        "layout_type": layout,

        "central_gap_line_count": central_gap_lines,

        "substantial_line_count": substantial_lines,

        "reading_order_verified": False,

    }


# ============================================================
# MATHEMATICAL AND ENCODING WARNINGS
# ============================================================


def inspect_special_glyphs(page):

    math_font_count = 0

    private_use_count = 0

    replacement_count = 0

    candidates = []

    for index, character in enumerate(
        page["characters"]
    ):

        text = character["text"]

        font = (
            character.get("font_name") or ""
        ).casefold()

        reasons = []

        if "math" in font or "symbol" in font:

            math_font_count += 1

            reasons.append(
                "mathematical_or_symbol_font"
            )

        if any(
            unicodedata.category(char) == "Co"
            for char in text
        ):

            private_use_count += 1

            reasons.append(
                "private_use_unicode"
            )

        if "\ufffd" in text:

            replacement_count += 1

            reasons.append(
                "replacement_character"
            )

        if reasons:

            candidates.append({

                "source_character_index": index,

                "text": text,

                "font_name":
                    character.get("font_name"),

                "font_size":
                    character["font_size"],

                "bbox":
                    list(character["bbox"]),

                "reasons": reasons,

            })

    return {

        "mathematical_font_glyph_count":
            math_font_count,

        "private_use_glyph_count":
            private_use_count,

        "replacement_glyph_count":
            replacement_count,

        "glyph_candidates": candidates,

        "mathematical_structure_verified": False,

    }


# ============================================================
# COMPLETE SPATIAL DOCUMENT RECONSTRUCTION
# ============================================================


def reconstruct_document_layout(report):

    pages = []

    for page in report["pages"]:

        lines = reconstruct_text_lines(page)

        layout = assess_page_layout(
            page,
            lines
        )

        glyphs = inspect_special_glyphs(page)

        indices = [

            word["source_word_index"]

            for line in lines

            for word in line["words"]

        ]

        if sorted(indices) != list(
            range(len(page["words"]))
        ):

            raise ValueError(
                "Spatial reconstruction lost or duplicated words."
            )

        pages.append({

            "page_number": page["page_number"],

            "page_bbox": list(page["page_bbox"]),

            "source_word_count": len(page["words"]),

            "line_count": len(lines),

            "layout_assessment": layout,

            "lines": lines,

            "geometric_text": "\n".join(

                line["text"]

                for line in lines

            ),

            "glyph_analysis": glyphs,

        })

    return {

        "layout_version": LAYOUT_VERSION,

        "source": dict(report["source"]),

        "source_parser_version":
            report["parser_version"],

        "source_parser_engine_version":
            report["parser_engine_version"],

        "summary": {

            "page_count": len(pages),

            "line_count": sum(
                page["line_count"]
                for page in pages
            ),

            "preserved_word_count": sum(
                page["source_word_count"]
                for page in pages
            ),

            "mathematical_font_glyph_count": sum(

                page["glyph_analysis"][
                    "mathematical_font_glyph_count"
                ]

                for page in pages

            ),

            "private_use_glyph_count": sum(

                page["glyph_analysis"][
                    "private_use_glyph_count"
                ]

                for page in pages

            ),

        },

        "pages": pages,

        "reading_order_verified": False,

        "equations_reconstructed": False,

        "scientifically_verified": False,

    }

