"""Spatial recognition of mathematical superscripts and subscripts."""

from bisect import bisect_left, bisect_right
from collections import Counter
from copy import deepcopy

from .document_symbols import interpret_glyph

from .document_mathematics import inspect_mathematical_glyph


SCRIPT_RECOGNITION_VERSION = "1.0.0"


# ============================================================
# GLYPH GEOMETRY
# ============================================================


def vertical_center(glyph):

    return (
        glyph["bbox"][1] + glyph["bbox"][3]
    ) / 2


def horizontal_center(glyph):

    return (
        glyph["bbox"][0] + glyph["bbox"][2]
    ) / 2


def prepare_glyph(character, index):

    glyph = {

        "source_character_index": index,

        "text": character["text"],

        "font_name": character.get("font_name"),

        "font_size": character["font_size"],

        "bbox": list(character["bbox"]),

        "signals": inspect_mathematical_glyph(
            character
        ),

    }

    return interpret_glyph(glyph)


def explicit_script_role(glyph):

    interpretations = glyph["character_interpretations"]

    roles = {
        item["script_role"]
        for item in interpretations
    }

    if len(roles) == 1:

        return next(iter(roles))

    return None


# ============================================================
# MATHEMATICAL GLYPH ELIGIBILITY
# ============================================================


def eligible_base(glyph):

    text = glyph["interpreted_text"]

    if not text:

        return False

    if explicit_script_role(glyph) is not None:

        return False

    return (

        len(text) == 1

        and (
            text.isalnum()
            or text in ")]}"
        )

    )


def eligible_script(glyph):

    text = glyph["interpreted_text"]

    if not text or len(text) != 1:

        return False

    return (

        text.isalnum()

        or text in "+-−±∓′"

    )


def has_mathematical_signal(glyph):

    signals = set(
        glyph["source_glyph"]["signals"]
    )

    return bool(signals.intersection({

        "mathematical_font",

        "mathematical_unicode",

        "greek_symbol",

        "unicode_script",

    }))


# ============================================================
# SPATIAL SCRIPT RELATIONSHIP
# ============================================================


def assess_script_relationship(
    base,
    script,
    *,
    mathematical_context=False
):
    """Propose a relationship between two spatial glyphs."""

    if not eligible_base(base):

        return None

    if not eligible_script(script):

        return None

    b = base["source_glyph"]

    s = script["source_glyph"]

    if (
        b["source_character_index"]
        == s["source_character_index"]
    ):

        return None

    base_size = b["font_size"]

    script_size = s["font_size"]

    if base_size <= 0 or script_size <= 0:

        return None

    if horizontal_center(s) <= horizontal_center(b):

        return None

    size_ratio = script_size / base_size

    horizontal_gap = (

        s["bbox"][0] - b["bbox"][2]

    ) / base_size

    # PDF coordinates increase downwards.
    # Therefore positive displacement means raised text.

    vertical_displacement = (

        vertical_center(b) - vertical_center(s)

    ) / base_size

    explicit_role = explicit_script_role(script)

    if not -0.30 <= horizontal_gap <= 0.65:

        return None

    if explicit_role is None:

        if not (

            mathematical_context

            or has_mathematical_signal(base)

            or has_mathematical_signal(script)

        ):

            return None

        if not 0.35 <= size_ratio <= 0.90:

            return None

        if not 0.16 <= abs(vertical_displacement) <= 1.0:

            return None

        role = (

            "superscript"

            if vertical_displacement > 0

            else "subscript"

        )

        method = "relative_glyph_geometry"

    else:

        if abs(vertical_displacement) > 1.0:

            return None

        # Reject strongly contradictory spatial evidence.

        if (
            explicit_role == "superscript"
            and vertical_displacement < -0.16
        ):

            return None

        if (
            explicit_role == "subscript"
            and vertical_displacement > 0.16
        ):

            return None

        role = explicit_role

        method = "explicit_unicode_script_and_proximity"

    # This score is a geometric ranking heuristic,
    # not a probability of scientific correctness.

    score = (

        abs(horizontal_gap)

        + 0.25 * abs(
            abs(vertical_displacement) - 0.35
        )

        + 0.10 * abs(size_ratio - 0.70)

    )

    return {

        "relationship_type": role,

        "recognition_method": method,

        "base_glyph": deepcopy(base),

        "script_glyph": deepcopy(script),

        "font_size_ratio": size_ratio,

        "normalized_horizontal_gap":
            horizontal_gap,

        "normalized_vertical_displacement":
            vertical_displacement,

        "geometric_ranking_score": score,

        "review_required": True,

        "mathematical_structure_verified": False,

    }


# ============================================================
# PAGE-WIDE SCRIPT DETECTION
# ============================================================


def detect_page_scripts(page, context_indices):

    glyphs = [

        prepare_glyph(character, index)

        for index, character in enumerate(
            page["characters"]
        )

        if character["text"].strip()

    ]

    bases = sorted(

        (
            glyph
            for glyph in glyphs
            if eligible_base(glyph)
        ),

        key=lambda item: (

            item["source_glyph"]["bbox"][2],

            item["source_glyph"][
                "source_character_index"
            ],

        ),

    )

    right_edges = [

        item["source_glyph"]["bbox"][2]

        for item in bases

    ]

    maximum_size = max(

        (
            item["source_glyph"]["font_size"]
            for item in bases
        ),

        default=0.0,

    )

    relationships = []

    for script in glyphs:

        if not eligible_script(script):

            continue

        source = script["source_glyph"]

        index = source["source_character_index"]

        x0 = source["bbox"][0]

        start = bisect_left(

            right_edges,

            x0 - 0.65 * maximum_size,

        )

        end = bisect_right(

            right_edges,

            x0 + 0.30 * maximum_size,

        )

        possibilities = []

        for base in bases[start:end]:

            base_index = base["source_glyph"][
                "source_character_index"
            ]

            # Restrict detection to the mathematical
            # candidate context and nearby glyphs.

            if (
                index not in context_indices
                and base_index not in context_indices
            ):

                continue

            relationship = assess_script_relationship(

                base,

                script,

                mathematical_context=(

                    index in context_indices

                    and base_index in context_indices

                ),

            )

            if relationship is not None:

                possibilities.append(relationship)

        if not possibilities:

            continue

        possibilities.sort(

            key=lambda item: (

                item["geometric_ranking_score"],

                item["base_glyph"]["source_glyph"][
                    "source_character_index"
                ],

            )

        )

        best = possibilities[0]

        ambiguous = (

            len(possibilities) > 1

            and (

                possibilities[1][
                    "geometric_ranking_score"
                ]

                - best["geometric_ranking_score"]

            ) <= 0.15

        )

        relationships.append({

            **best,

            "page_number": page["page_number"],

            "attachment_status": (

                "ambiguous_attachment"

                if ambiguous

                else "proposed_attachment"

            ),

            "alternative_base_count":
                len(possibilities) - 1,

            "alternative_attachments":
                possibilities[1:],

            "scientifically_verified": False,

        })

    return relationships


# ============================================================
# COMPLETE SCIENTIFIC DOCUMENT ANALYSIS
# ============================================================


def detect_document_scripts(original, symbols):

    if original["source"] != symbols["source"]:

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

    context_indices = {

        page_number: set()

        for page_number in page_map

    }

    seen = set()

    for candidate in symbols["candidates"]:

        number = candidate["page_number"]

        if number not in page_map:

            raise ValueError("Unknown source page.")

        page = page_map[number]

        for item in candidate["interpreted_glyphs"]:

            glyph = item["source_glyph"]

            index = glyph["source_character_index"]

            if (
                type(index) is not int
                or not 0 <= index < len(page["characters"])
            ):

                raise ValueError(
                    "Invalid source character index."
                )

            if (number, index) in seen:

                raise ValueError(
                    "Duplicate source glyph identity."
                )

            seen.add((number, index))

            original_glyph = page["characters"][index]

            for field in (

                "text",

                "font_name",

                "font_size",

                "bbox",

            ):

                if glyph[field] != original_glyph[field]:

                    raise ValueError(
                        "Original glyph provenance mismatch."
                    )

            context_indices[number].add(index)

    relationships = []

    for number, page in sorted(page_map.items()):

        relationships.extend(

            detect_page_scripts(

                page,

                context_indices[number],

            )

        )

    for number, relationship in enumerate(
        relationships,
        start=1
    ):

        relationship["relationship_id"] = number

    distribution = Counter(

        item["relationship_type"]

        for item in relationships

    )

    statuses = Counter(

        item["attachment_status"]

        for item in relationships

    )

    return {

        "script_recognition_version":
            SCRIPT_RECOGNITION_VERSION,

        "source": deepcopy(original["source"]),

        "source_symbol_interpretation_version":
            symbols["symbol_interpretation_version"],

        "summary": {

            "page_count": len(page_map),

            "relationship_candidate_count":
                len(relationships),

            "superscript_candidate_count":
                distribution["superscript"],

            "subscript_candidate_count":
                distribution["subscript"],

            "attachment_status_distribution":
                dict(statuses),

            "pages_with_script_candidates": len({

                item["page_number"]

                for item in relationships

            }),

        },

        "relationships": relationships,

        "equations_reconstructed": False,

        "mathematical_structure_verified": False,

        "scientifically_verified": False,

    }

