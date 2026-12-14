"""Conservative interpretation of scientific mathematical glyphs."""

import re
import unicodedata

from copy import deepcopy
from collections import Counter


SYMBOL_INTERPRETATION_VERSION = "1.0.0"


# ============================================================
# FONT-SPECIFIC SYMBOL INTERPRETATION
# ============================================================

# Limited candidate mappings based on Adobe Symbol encoding.
# Private-use characters must never be interpreted independently
# of their original font.

SYMBOL_FONT_CANDIDATES = {

    "\uf061": "α",
    "\uf062": "β",
    "\uf067": "γ",
    "\uf064": "δ",
    "\uf065": "ε",
    "\uf071": "θ",
    "\uf06c": "λ",
    "\uf06d": "μ",
    "\uf070": "π",
    "\uf072": "ρ",
    "\uf073": "σ",
    "\uf074": "τ",
    "\uf066": "φ",
    "\uf063": "χ",
    "\uf079": "ψ",
    "\uf077": "ω",
    "\uf0b0": "°",
    "\uf0b1": "±",
    "\uf0b4": "×",

}


def normalize_font_name(font_name):

    if not font_name:

        return ""

    # Remove conventional six-letter PDF font subset prefix.

    return re.sub(

        r"^[A-Z]{6}\+",

        "",

        font_name,

    ).casefold()


# ============================================================
# UNICODE CHARACTER INTERPRETATION
# ============================================================


def describe_codepoint(character):

    return {

        "character": character,

        "codepoint": f"U+{ord(character):04X}",

        "unicode_name": unicodedata.name(
            character,
            "UNNAMED"
        ),

        "unicode_category":
            unicodedata.category(character),

        "unicode_decomposition":
            unicodedata.decomposition(character),

    }


def interpret_character(character, font_name=None):

    if not isinstance(character, str) or len(character) != 1:

        raise ValueError(
            "Expected one Unicode character."
        )

    description = describe_codepoint(character)

    name = description["unicode_name"]

    category = description["unicode_category"]

    decomposition = description["unicode_decomposition"]

    normalized_font = normalize_font_name(
        font_name
    )

    result = {

        **description,

        "interpreted_character": character,

        "interpretation_status": "unchanged",

        "interpretation_method":
            "original_unicode_character",

        "mathematical_style": None,

        "script_role": None,

        "review_required": False,

        "semantic_meaning_verified": False,

    }

    # ========================================================
    # UNRESOLVED ENCODING
    # ========================================================

    if character == "\ufffd":

        result.update({

            "interpreted_character": None,

            "interpretation_status": "unresolved",

            "interpretation_method":
                "unicode_replacement_character",

            "review_required": True,

        })

        return result

    # ========================================================
    # PRIVATE-USE UNICODE
    # ========================================================

    if category == "Co":

        candidate = None

        if normalized_font in ("symbol", "symbolmt"):

            candidate = SYMBOL_FONT_CANDIDATES.get(
                character
            )

        result.update({

            "interpreted_character": candidate,

            "interpretation_status": (

                "font_mapping_candidate"

                if candidate is not None

                else "unresolved"

            ),

            "interpretation_method": (

                "adobe_symbol_private_use_candidate"

                if candidate is not None

                else "unresolved_private_use_character"

            ),

            "review_required": True,

        })

        return result

    # ========================================================
    # EXPLICIT UNICODE SUPERSCRIPTS AND SUBSCRIPTS
    # ========================================================

    if decomposition.startswith(
        ("<super>", "<sub>")
    ):

        parts = decomposition.split()

        role = (

            "superscript"

            if parts[0] == "<super>"

            else "subscript"

        )

        base = "".join(

            chr(int(codepoint, 16))

            for codepoint in parts[1:]

        )

        result.update({

            "interpreted_character": base,

            "interpretation_status":
                "unicode_script_recognized",

            "interpretation_method":
                "unicode_script_decomposition",

            "script_role": role,

        })

        return result

    # ========================================================
    # MATHEMATICAL ALPHANUMERIC CHARACTERS
    # ========================================================

    if decomposition.startswith("<font>"):

        parts = decomposition.split()

        base = "".join(

            chr(int(codepoint, 16))

            for codepoint in parts[1:]

        )

        result.update({

            "interpreted_character": base,

            "interpretation_status":
                "styled_character_recognized",

            "interpretation_method":
                "unicode_font_decomposition",

            # Preserve the complete original Unicode name,
            # including mathematical style information.

            "mathematical_style": name,

        })

        return result

    return result


# ============================================================
# COMPLETE GLYPH INTERPRETATION
# ============================================================


def interpret_glyph(glyph):

    interpretations = [

        interpret_character(

            character,

            glyph.get("font_name"),

        )

        for character in glyph["text"]

    ]

    unresolved = any(

        item["interpreted_character"] is None

        for item in interpretations

    )

    interpreted_text = (

        None

        if unresolved

        else "".join(

            item["interpreted_character"]

            for item in interpretations

        )

    )

    return {

        "source_glyph": deepcopy(glyph),

        "character_interpretations": interpretations,

        "interpreted_text": interpreted_text,

        "contains_unresolved_character": unresolved,

        "review_required": any(

            item["review_required"]

            for item in interpretations

        ),

        "mathematical_structure_verified": False,

        "scientifically_verified": False,

    }


# ============================================================
# COMPLETE SCIENTIFIC DOCUMENT INTERPRETATION
# ============================================================


def interpret_document_symbols(mathematics_report):

    candidates = []

    character_statuses = Counter()

    unique_symbols = set()

    review_symbols = set()

    seen_glyphs = set()

    glyph_count = 0

    for candidate in mathematics_report["candidates"]:

        interpreted_glyphs = []

        for glyph in candidate["source_glyphs"]:

            identity = (

                candidate["page_number"],

                glyph["source_character_index"],

            )

            if identity in seen_glyphs:

                raise ValueError(
                    "Duplicate source glyph identity."
                )

            seen_glyphs.add(identity)

            interpretation = interpret_glyph(
                glyph
            )

            interpreted_glyphs.append(
                interpretation
            )

            glyph_count += 1

            for item in interpretation[
                "character_interpretations"
            ]:

                character_statuses[
                    item["interpretation_status"]
                ] += 1

                unique_symbols.add(
                    item["character"]
                )

                if item["review_required"]:

                    review_symbols.add((
                        item["character"],
                        glyph.get("font_name") or "",
                    ))

        context = {

            key: deepcopy(value)

            for key, value in candidate.items()

            if key != "source_glyphs"

        }

        candidates.append({

            **context,

            "interpreted_glyphs":
                interpreted_glyphs,

            "symbol_review_required": any(

                item["review_required"]

                for item in interpreted_glyphs

            ),

            "unresolved_glyph_count": sum(

                item["contains_unresolved_character"]

                for item in interpreted_glyphs

            ),

            "mathematical_structure_verified": False,

            "scientifically_verified": False,

        })

    return {

        "symbol_interpretation_version":
            SYMBOL_INTERPRETATION_VERSION,

        "unicode_database_version":
            unicodedata.unidata_version,

        "source": dict(
            mathematics_report["source"]
        ),

        "source_mathematics_version":
            mathematics_report["mathematics_version"],

        "summary": {

            "candidate_count": len(candidates),

            "preserved_glyph_count": glyph_count,

            "unique_source_character_count":
                len(unique_symbols),

            "character_interpretation_distribution":
                dict(character_statuses),

            "candidates_requiring_symbol_review": sum(

                candidate["symbol_review_required"]

                for candidate in candidates

            ),

            "unresolved_glyph_count": sum(

                candidate["unresolved_glyph_count"]

                for candidate in candidates

            ),

            "distinct_review_symbol_font_pairs":
                len(review_symbols),

        },

        "review_symbol_font_pairs": [

            {

                "character": character,

                "font_name": font_name,

                "codepoint":
                    f"U+{ord(character):04X}",

            }

            for character, font_name in sorted(
                review_symbols
            )

        ],

        "candidates": candidates,

        "equations_reconstructed": False,

        "mathematical_structure_verified": False,

        "scientifically_verified": False,

    }

