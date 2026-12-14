"""Spatial recognition of scientific mathematical regions."""

from collections import Counter
from copy import deepcopy
from math import isfinite

from .document_mathematics import inspect_mathematical_glyph
from .document_symbols import interpret_glyph


REGION_VERSION = "1.0.0"


def center(bbox):

    return (
        (bbox[0] + bbox[2]) / 2,
        (bbox[1] + bbox[3]) / 2,
    )


def union_boxes(boxes):

    return [
        min(box[0] for box in boxes),
        min(box[1] for box in boxes),
        max(box[2] for box in boxes),
        max(box[3] for box in boxes),
    ]


def prepare_glyph(character, index):

    return interpret_glyph({

        "source_character_index": index,

        "text": character["text"],

        "font_name": character.get("font_name"),

        "font_size": character["font_size"],

        "bbox": list(character["bbox"]),

        "signals": inspect_mathematical_glyph(character),

    })


def source_box(glyph):

    return glyph["source_glyph"]["bbox"]


def math_signal(glyph):

    return bool(

        set(glyph["source_glyph"]["signals"]).intersection({

            "mathematical_font",

            "mathematical_unicode",

            "greek_symbol",

            "unicode_script",

            "mathematical_operator",

        })

    )


# ============================================================
# GRAPHICAL FRACTION BAR CANDIDATES
# ============================================================


def normalize_vector_bar(element, kind, index):

    bbox = [

        float(element[key])

        for key in ("x0", "top", "x1", "bottom")

    ]

    if not all(isfinite(value) for value in bbox):

        return None

    width = bbox[2] - bbox[0]

    height = bbox[3] - bbox[1]

    # Reject long page separators and thick graphical objects.

    if not 6 <= width <= 120:

        return None

    if not 0 <= height <= 1.5:

        return None

    if height > width * 0.1:

        return None

    return {

        "object_type": kind,

        "source_object_index": index,

        "bbox": bbox,

        "width": width,

        "height": height,

    }


def extract_vector_bars(pdf_page):

    bars = []

    for kind, elements in (

        ("line", pdf_page.lines),

        ("rectangle", pdf_page.rects),

    ):

        for index, element in enumerate(elements):

            bar = normalize_vector_bar(
                element,
                kind,
                index,
            )

            if bar is not None:

                bars.append(bar)

    return bars


# ============================================================
# FRACTION STRUCTURE RECOGNITION
# ============================================================


def assess_fraction_bar(bar, glyphs):

    x0, top, x1, bottom = bar["bbox"]

    _, bar_y = center(bar["bbox"])

    above = []

    below = []

    for glyph in glyphs:

        bbox = source_box(glyph)

        x, y = center(bbox)

        size = glyph["source_glyph"]["font_size"]

        if size <= 0:

            continue

        # The glyph should overlap the horizontal extent
        # of the proposed fraction.

        if not x0 - 2 <= x <= x1 + 2:

            continue

        # Search only within a small local mathematical region.

        distance = min(24.0, size * 2.0)

        if (
            0 < bar_y - y <= distance
            and bbox[3] <= top + 1
        ):

            above.append(glyph)

        elif (
            0 < y - bar_y <= distance
            and bbox[1] >= bottom - 1
        ):

            below.append(glyph)

    if not above or not below:

        return None

    # Require mathematical evidence on at least one side.
    # This reduces false positives from ordinary table rules.

    if not any(

        math_signal(glyph)

        for glyph in above + below

    ):

        return None

    def spatial_order(glyph):

        return (

            source_box(glyph)[0],

            source_box(glyph)[1],

            glyph["source_glyph"]["source_character_index"],

        )

    above.sort(key=spatial_order)

    below.sort(key=spatial_order)

    return {

        "region_type": "graphical_fraction_candidate",

        "fraction_bar": deepcopy(bar),

        "numerator_glyph_candidates": deepcopy(above),

        "denominator_glyph_candidates": deepcopy(below),

        "bbox": union_boxes([

            bar["bbox"],

            *[source_box(glyph) for glyph in above + below],

        ]),

        "review_required": True,

        "mathematical_structure_verified": False,

    }


# ============================================================
# INLINE DIVISION AND RADICAL RECOGNITION
# ============================================================


def detect_inline_regions(candidate):

    glyphs = [

        prepare_glyph(
            glyph,
            glyph["source_character_index"],
        )

        for glyph in candidate["source_glyphs"]

    ]

    glyphs.sort(

        key=lambda glyph: (

            source_box(glyph)[0],

            source_box(glyph)[1],

            glyph["source_glyph"]["source_character_index"],

        )

    )

    regions = []

    for index, glyph in enumerate(glyphs):

        text = glyph["interpreted_text"]

        if text not in ("/", "÷", "∕", "⁄", "√", "∛", "∜"):

            continue

        previous = glyphs[index - 1] if index > 0 else None

        following = (

            glyphs[index + 1]

            if index + 1 < len(glyphs)

            else None

        )

        neighbors = [

            item

            for item in (previous, following)

            if item is not None

        ]

        if text in ("/", "÷", "∕", "⁄"):

            if previous is None or following is None:

                continue

            if not any(math_signal(item) for item in neighbors):

                if not any(

                    (item["interpreted_text"] or "").isdigit()

                    for item in neighbors

                ):

                    continue

            kind = "inline_division_candidate"

        else:

            kind = "radical_candidate"

        regions.append({

            "region_type": kind,

            "operator_glyph": deepcopy(glyph),

            "neighboring_glyphs": deepcopy(neighbors),

            "source_candidate_id": candidate["candidate_id"],

            "source_line_locator":
                deepcopy(candidate.get("source_line_locator")),

            "source_text": candidate["source_text"],

            "bbox": union_boxes([

                source_box(glyph),

                *[source_box(item) for item in neighbors],

            ]),

            # The neighboring glyphs are not necessarily
            # the full mathematical operands.

            "operand_boundaries_verified": False,

            "review_required": True,

            "mathematical_structure_verified": False,

        })

    return regions


# ============================================================
# COMPLETE DOCUMENT MATHEMATICAL REGIONS
# ============================================================


def recognize_math_regions(
    original,
    mathematics,
    structures,
    vector_pages,
):

    if not (

        original["source"]
        == mathematics["source"]
        == structures["source"]

    ):

        raise ValueError("Scientific document source mismatch.")

    page_map = {

        page["page_number"]: page

        for page in original["pages"]

    }

    if len(page_map) != len(original["pages"]):

        raise ValueError("Duplicate source page identity.")

    if set(vector_pages) != set(page_map):

        raise ValueError("Vector page inventory mismatch.")

    regions = []

    # First preserve the previously detected script structures.

    for structure in structures["structures"]:

        number = structure["page_number"]

        if number not in page_map:

            raise ValueError("Unknown structure page.")

        regions.append({

            "region_type": structure["structure_type"],

            "page_number": number,

            "source_structure_id": structure["structure_id"],

            "script_structure": deepcopy(structure),

            "bbox": list(structure["bbox"]),

            "review_required": True,

            "mathematical_structure_verified": False,

        })

    # Detect inline mathematical operators.

    for candidate in mathematics["candidates"]:

        number = candidate["page_number"]

        if number not in page_map:

            raise ValueError("Unknown mathematical candidate page.")

        page = page_map[number]

        for glyph in candidate["source_glyphs"]:

            index = glyph["source_character_index"]

            if type(index) is not int or not (
                0 <= index < len(page["characters"])
            ):

                raise ValueError("Invalid source glyph index.")

            original_glyph = page["characters"][index]

            for field in ("text", "font_name", "font_size", "bbox"):

                if glyph[field] != original_glyph[field]:

                    raise ValueError("Source glyph mismatch.")

        for region in detect_inline_regions(candidate):

            region["page_number"] = number

            regions.append(region)

    # Detect possible fraction bars in graphical geometry.

    for number, page in sorted(page_map.items()):

        glyphs = [

            prepare_glyph(character, index)

            for index, character in enumerate(page["characters"])

            if character["text"].strip()

        ]

        for bar in vector_pages[number]:

            region = assess_fraction_bar(bar, glyphs)

            if region is not None:

                region["page_number"] = number

                regions.append(region)

    regions.sort(

        key=lambda region: (

            region["page_number"],

            region["bbox"][1],

            region["bbox"][0],

            region["region_type"],

        )

    )

    for number, region in enumerate(regions, start=1):

        region["region_id"] = number

        region["scientifically_verified"] = False

    return {

        "region_version": REGION_VERSION,

        "source": deepcopy(original["source"]),

        "summary": {

            "page_count": len(page_map),

            "region_count": len(regions),

            "preserved_script_structure_count":
                len(structures["structures"]),

            "vector_bar_candidate_count": sum(

                len(bars)

                for bars in vector_pages.values()

            ),

            "region_type_distribution": dict(Counter(

                region["region_type"]

                for region in regions

            )),

        },

        "regions": regions,

        "equations_reconstructed": False,

        "mathematical_structure_verified": False,

        "scientifically_verified": False,

    }

