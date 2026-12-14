"""Scientific mathematical expression candidate detection."""

import re
import unicodedata

from collections import Counter, defaultdict


MATHEMATICS_VERSION = "1.0.0"

MATHEMATICAL_OPERATORS = frozenset(
    "=<>±∓×÷∝∞∫∑∏√≤≥≈≠∂∇∈∉⊗⊕"
)

MATHEMATICAL_SIGNALS = frozenset({

    "mathematical_font",

    "greek_symbol",

    "mathematical_unicode",

    "mathematical_operator",

    "unicode_script",

})


# ============================================================
# MATHEMATICAL GLYPH RECOGNITION
# ============================================================


def inspect_mathematical_glyph(character):
    """Identify mathematical signals without modifying source text."""

    text = character["text"]

    font = (
        character.get("font_name") or ""
    ).casefold()

    signals = set()

    if any(

        name in font

        for name in (
            "math",
            "symbol",
            "cmsy",
            "cmmi",
            "cmex",
            "stix",
        )

    ):

        signals.add("mathematical_font")

    for symbol in text:

        name = unicodedata.name(
            symbol,
            ""
        )

        category = unicodedata.category(
            symbol
        )

        decomposition = unicodedata.decomposition(
            symbol
        )

        if name.startswith("GREEK "):

            signals.add("greek_symbol")

        if name.startswith("MATHEMATICAL "):

            signals.add("mathematical_unicode")

        if (
            symbol in MATHEMATICAL_OPERATORS
            or category == "Sm"
        ):

            signals.add("mathematical_operator")

        if decomposition.startswith(
            ("<super>", "<sub>")
        ):

            signals.add("unicode_script")

        if category == "Co":

            signals.add("private_use_unicode")

        if symbol == "\ufffd":

            signals.add("replacement_character")

    return sorted(signals)


# ============================================================
# TEXTUAL MATHEMATICAL SIGNALS
# ============================================================


def inspect_mathematical_text(text):

    signals = set()

    # Examples: 44.09 ± 0.76, 8.6 ± 1.2

    if re.search(

        r"\d+(?:\.\d+)?\s*[±∓]\s*\d+",

        text,

    ):

        signals.add("numerical_uncertainty")

    # Examples: x = 5, R = GM/c2

    if re.search(

        r"\w\s*=\s*\w",

        text,

    ):

        signals.add("equality_expression")

    # Examples: 2.6×10-8, 3.2 × 10

    if re.search(

        r"\d+(?:\.\d+)?\s*[×·]\s*10",

        text,

    ):

        signals.add("scientific_notation_candidate")

    return sorted(signals)


# ============================================================
# SPATIAL SOURCE ASSOCIATION
# ============================================================


def glyph_center(character):

    x0, top, x1, bottom = character["bbox"]

    return (

        (x0 + x1) / 2,

        (top + bottom) / 2,

    )


def contains_glyph(bbox, character):

    x, y = glyph_center(character)

    x0, top, x1, bottom = bbox

    return (

        x0 <= x <= x1

        and top <= y <= bottom

    )


def union_bounding_boxes(boxes):

    return [

        min(box[0] for box in boxes),

        min(box[1] for box in boxes),

        max(box[2] for box in boxes),

        max(box[3] for box in boxes),

    ]


def associate_page_glyphs(page, lines):
    """Associate glyphs with source lines, retaining unmatched glyphs."""

    associations = defaultdict(list)

    unmatched = []

    for index, character in enumerate(
        page["characters"]
    ):

        if not character["text"].strip():

            continue

        matching = [

            line

            for line in lines

            if contains_glyph(

                line["locator"]["bbox"],

                character,

            )

        ]

        if not matching:

            unmatched.append(index)

            continue

        _, center_y = glyph_center(character)

        # Select the closest vertical center when line
        # bounding boxes overlap.

        selected = min(

            matching,

            key=lambda line: (

                abs(

                    center_y

                    - (

                        line["locator"]["bbox"][1]

                        + line["locator"]["bbox"][3]

                    ) / 2

                ),

                line["locator"]["line_number"],

            ),

        )

        associations[

            selected["locator"]["line_number"]

        ].append(index)

    return dict(associations), unmatched


def make_glyph_record(page, index):

    character = page["characters"][index]

    return {

        "source_character_index": index,

        "text": character["text"],

        "font_name": character.get("font_name"),

        "font_size": character["font_size"],

        "bbox": list(character["bbox"]),

        "signals": inspect_mathematical_glyph(
            character
        ),

    }


# ============================================================
# MATHEMATICAL LINE CANDIDATES
# ============================================================


def detect_line_candidate(page, line, indices, block):

    glyphs = [

        make_glyph_record(page, index)

        for index in indices

    ]

    glyph_signals = {

        signal

        for glyph in glyphs

        for signal in glyph["signals"]

    }

    text_signals = inspect_mathematical_text(
        line["text"]
    )

    signals = sorted(
        glyph_signals.union(text_signals)
    )

    if not signals:

        return None

    mathematical_evidence = bool(

        glyph_signals.intersection(
            MATHEMATICAL_SIGNALS
        )

        or text_signals

    )

    marked_glyphs = [

        glyph

        for glyph in glyphs

        if glyph["signals"]

    ]

    return {

        "candidate_type": (

            "mathematical_line_candidate"

            if mathematical_evidence

            else "encoding_review_candidate"

        ),

        "page_number": page["page_number"],

        "block_id": block["block_id"],

        "block_type": block["block_type"],

        "section_id": block["section_id"],

        "section_type": block["section_type"],

        "document_part": block["document_part"],

        "source_line_locator": line["locator"],

        "source_text": line["text"],

        "source_glyphs": glyphs,

        "marked_glyph_count": len(marked_glyphs),

        "signals": signals,

        "candidate_bbox": (

            union_bounding_boxes([

                glyph["bbox"]

                for glyph in marked_glyphs

            ])

            if marked_glyphs

            else list(line["locator"]["bbox"])

        ),

        "encoding_review_required": bool(

            glyph_signals.intersection({

                "private_use_unicode",

                "replacement_character",

            })

        ),

        "layout_review_required":

            line["layout_review_required"],

        "mathematical_structure_verified": False,

        "scientifically_verified": False,

    }


# ============================================================
# COMPLETE DOCUMENT MATHEMATICAL DETECTION
# ============================================================


def detect_document_mathematics(original, paragraphs):

    if original["source"] != paragraphs["source"]:

        raise ValueError(
            "Scientific document source mismatch."
        )

    page_map = {

        page["page_number"]: page

        for page in original["pages"]

    }

    if len(page_map) != len(original["pages"]):

        raise ValueError(
            "Duplicate source page identity."
        )

    page_lines = defaultdict(list)

    block_map = {}

    for block in paragraphs["blocks"]:

        for line in block["source_lines"]:

            locator = line["locator"]

            page_number = locator["page_number"]

            identity = (

                page_number,

                locator["line_number"],

            )

            if page_number not in page_map:

                raise ValueError(
                    "Unknown source page."
                )

            if identity in block_map:

                raise ValueError(
                    "Duplicate scientific source line."
                )

            page_lines[page_number].append(line)

            block_map[identity] = block

    candidates = []

    total_unassigned_glyphs = 0

    for page_number, page in sorted(
        page_map.items()
    ):

        lines = sorted(

            page_lines[page_number],

            key=lambda line: (

                line["locator"]["line_number"]

            ),

        )

        associated, unmatched = associate_page_glyphs(
            page,
            lines
        )

        for line in lines:

            number = line["locator"]["line_number"]

            candidate = detect_line_candidate(

                page,

                line,

                associated.get(number, []),

                block_map[(page_number, number)],

            )

            if candidate is not None:

                candidates.append(candidate)

        # Preserve mathematical glyphs falling outside line
        # boundaries, including possible detached scripts.

        for index in unmatched:

            glyph = make_glyph_record(
                page,
                index
            )

            if not glyph["signals"]:

                continue

            total_unassigned_glyphs += 1

            candidates.append({

                "candidate_type":
                    "unassigned_glyph_candidate",

                "page_number": page_number,

                "block_id": None,

                "section_id": None,

                "source_line_locator": None,

                "source_text": glyph["text"],

                "source_glyphs": [glyph],

                "marked_glyph_count": 1,

                "candidate_bbox": glyph["bbox"],

                "signals": glyph["signals"],

                "encoding_review_required": bool(

                    set(glyph["signals"]).intersection({

                        "private_use_unicode",

                        "replacement_character",

                    })

                ),

                "layout_review_required": True,

                "mathematical_structure_verified": False,

                "scientifically_verified": False,

            })

    for number, candidate in enumerate(
        candidates,
        start=1
    ):

        candidate["candidate_id"] = number

    distribution = Counter(

        candidate["candidate_type"]

        for candidate in candidates

    )

    signal_distribution = Counter(

        signal

        for candidate in candidates

        for signal in candidate["signals"]

    )

    return {

        "mathematics_version": MATHEMATICS_VERSION,

        "source": dict(original["source"]),

        "source_parser_version":
            original["parser_version"],

        "source_paragraph_version":
            paragraphs["paragraph_version"],

        "summary": {

            "page_count": len(page_map),

            "candidate_count": len(candidates),

            "candidate_type_distribution":
                dict(distribution),

            "signal_distribution":
                dict(signal_distribution),

            "pages_with_candidates": len({

                candidate["page_number"]

                for candidate in candidates

            }),

            "unassigned_special_glyph_count":
                total_unassigned_glyphs,

            "encoding_review_count": sum(

                candidate["encoding_review_required"]

                for candidate in candidates

            ),

        },

        "candidates": candidates,

        "equations_reconstructed": False,

        "mathematical_structure_verified": False,

        "scientifically_verified": False,

    }

