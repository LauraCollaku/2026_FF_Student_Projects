"""Conservative structured mathematical representations."""

import re

from collections import Counter, defaultdict
from copy import deepcopy

from .document_math_regions import prepare_glyph


REPRESENTATION_VERSION = "1.0.0"


# ============================================================
# GLYPH UTILITIES
# ============================================================

def source(glyph):
    return glyph["source_glyph"]


def glyph_index(glyph):
    return source(glyph)["source_character_index"]


def center_y(glyph):
    bbox = source(glyph)["bbox"]
    return (bbox[1] + bbox[3]) / 2


def is_digit(glyph):
    return bool(re.fullmatch(
        r"[0-9]",
        glyph["interpreted_text"] or "",
    ))


# ============================================================
# CONSERVATIVE LATEX REPRESENTATION
# ============================================================

GREEK_LATEX = {
    "α": r"\alpha",
    "β": r"\beta",
    "γ": r"\gamma",
    "δ": r"\delta",
    "ε": r"\epsilon",
    "ϵ": r"\varepsilon",
    "ζ": r"\zeta",
    "η": r"\eta",
    "θ": r"\theta",
    "ϑ": r"\vartheta",
    "ι": r"\iota",
    "κ": r"\kappa",
    "λ": r"\lambda",
    "μ": r"\mu",
    "ν": r"\nu",
    "ξ": r"\xi",
    "π": r"\pi",
    "ρ": r"\rho",
    "σ": r"\sigma",
    "τ": r"\tau",
    "υ": r"\upsilon",
    "φ": r"\varphi",
    "ϕ": r"\phi",
    "χ": r"\chi",
    "ψ": r"\psi",
    "ω": r"\omega",
    "Γ": r"\Gamma",
    "Δ": r"\Delta",
    "Θ": r"\Theta",
    "Λ": r"\Lambda",
    "Ξ": r"\Xi",
    "Π": r"\Pi",
    "Σ": r"\Sigma",
    "Φ": r"\Phi",
    "Ψ": r"\Psi",
    "Ω": r"\Omega",
}

OPERATOR_LATEX = {
    "−": "-",
    "±": r"\pm",
    "∓": r"\mp",
    "×": r"\times",
    "÷": r"\div",
    "′": r"\prime",
}


def character_to_latex(character):

    if character["review_required"]:
        return None

    text = character["interpreted_character"]

    if not text:
        return None

    if text in GREEK_LATEX:
        latex = GREEK_LATEX[text]

    elif text in OPERATOR_LATEX:
        latex = OPERATOR_LATEX[text]

    elif re.fullmatch(r"[A-Za-z0-9.+\-=/()]", text):
        latex = text

    else:
        return None

    style = character["mathematical_style"]

    if style is not None:

        if style.startswith("MATHEMATICAL BOLD ITALIC "):
            latex = r"\boldsymbol{" + latex + "}"

        elif style.startswith("MATHEMATICAL BOLD "):
            if text in GREEK_LATEX:
                latex = r"\boldsymbol{" + latex + "}"
            else:
                latex = r"\mathbf{" + latex + "}"

        elif style.startswith("MATHEMATICAL ITALIC "):
            pass

        elif (
            style.startswith("MATHEMATICAL DOUBLE-STRUCK ")
            or style.startswith("DOUBLE-STRUCK ")
        ):
            latex = r"\mathbb{" + latex + "}"

        else:
            # Unsupported styling must not be silently lost.
            return None

    # Prevent a following ASCII letter from accidentally
    # becoming part of a LaTeX command name.
    if re.fullmatch(r"\\[A-Za-z]+", latex):
        latex += " "

    return latex


def glyphs_to_latex(glyphs):

    output = []

    for glyph in glyphs:

        for character in glyph["character_interpretations"]:

            latex = character_to_latex(character)

            if latex is None:
                return None

            output.append(latex)

    return "".join(output).rstrip()


# ============================================================
# CONTIGUOUS NUMERICAL BASE RECOGNITION
# ============================================================

def expand_numeric_base(base, page_glyphs, excluded_indices):

    if not is_digit(base):
        return [base]

    current = base
    selected = [base]

    scale = source(base)["font_size"]

    if scale <= 0:
        return selected

    used = {glyph_index(base)}

    # Recover neighboring baseline digits and decimal points.
    # Do not infer unary minus signs or algebraic operands.

    for _ in range(31):

        candidates = []

        for glyph in page_glyphs:

            index = glyph_index(glyph)

            if index in used or index in excluded_indices:
                continue

            if not (
                is_digit(glyph)
                or glyph["interpreted_text"] == "."
            ):
                continue

            g = source(glyph)
            c = source(current)

            if g["font_name"] != source(base)["font_name"]:
                continue

            if abs(g["font_size"] - scale) > 0.1 * scale:
                continue

            if abs(center_y(glyph) - center_y(base)) > 0.15 * scale:
                continue

            if g["bbox"][0] >= c["bbox"][0]:
                continue

            gap = c["bbox"][0] - g["bbox"][2]

            if -0.15 * scale <= gap <= 0.20 * scale:
                candidates.append(glyph)

        # Do not guess when several predecessor glyphs fit.
        if len(candidates) != 1:
            break

        current = candidates[0]
        used.add(glyph_index(current))
        selected.insert(0, current)

    text = "".join(
        glyph["interpreted_text"]
        for glyph in selected
    )

    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", text):
        return [base]

    return selected


# ============================================================
# STRUCTURED SCRIPT REPRESENTATION
# ============================================================

def make_script_expression(
    structure,
    page_glyphs,
    excluded_indices,
):

    base = structure["base_glyph"]

    base_glyphs = expand_numeric_base(
        base,
        page_glyphs,
        excluded_indices,
    )

    upper = deepcopy(structure["superscript_groups"])
    lower = deepcopy(structure["subscript_groups"])

    base_text = "".join(
        glyph["interpreted_text"]
        for glyph in base_glyphs
    )

    latex = glyphs_to_latex(base_glyphs)

    ambiguous = structure["ambiguous_attachment_present"]

    if ambiguous or len(upper) > 1 or len(lower) > 1:
        latex = None

    if latex is not None:

        for marker, groups in (
            ("^", upper),
            ("_", lower),
        ):

            if not groups:
                continue

            script_latex = glyphs_to_latex(
                groups[0]["source_glyphs"]
            )

            if script_latex is None:
                latex = None
                break

            latex += marker + "{" + script_latex + "}"

    all_glyphs = list(base_glyphs)

    for group in upper + lower:
        all_glyphs.extend(group["source_glyphs"])

    boxes = [
        source(glyph)["bbox"]
        for glyph in all_glyphs
    ]

    return {
        "node_type": "scripted_expression_candidate",

        "base": {
            "node_type": (
                "numeric_literal_candidate"
                if re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", base_text)
                else "symbol_candidate"
            ),
            "interpreted_text": base_text,
            "source_glyphs": deepcopy(base_glyphs),
        },

        "superscript_groups": upper,
        "subscript_groups": lower,

        "numeric_base_expanded": len(base_glyphs) > 1,

        "possible_asymmetric_uncertainty":
            structure["possible_asymmetric_uncertainty"],

        "latex_preview": latex,

        "bbox": [
            min(box[0] for box in boxes),
            min(box[1] for box in boxes),
            max(box[2] for box in boxes),
            max(box[3] for box in boxes),
        ],

        "representation_status": (
            "notation_preview_available"
            if latex is not None
            else "manual_review_required"
        ),

        # A superscript is not automatically a power.
        # A subscript is not automatically an index.
        "mathematical_semantics_assessed": False,

        "review_required": True,
        "mathematical_structure_verified": False,
        "scientifically_verified": False,
    }


# ============================================================
# INCOMPLETE MATHEMATICAL OPERATORS
# ============================================================

def make_incomplete_expression(region):

    kind = region["region_type"]

    if kind == "graphical_fraction_candidate":

        node = {
            "node_type": "fraction_candidate",

            "numerator_glyph_candidates":
                deepcopy(region["numerator_glyph_candidates"]),

            "denominator_glyph_candidates":
                deepcopy(region["denominator_glyph_candidates"]),

            "fraction_bar": deepcopy(region["fraction_bar"]),
        }

    elif kind in (
        "inline_division_candidate",
        "radical_candidate",
    ):

        node = {
            "node_type": kind,

            "operator_glyph":
                deepcopy(region["operator_glyph"]),

            "neighboring_glyphs":
                deepcopy(region["neighboring_glyphs"]),
        }

    else:
        raise ValueError(f"Unknown mathematical region: {kind}")

    node.update({
        "latex_preview": None,

        "bbox": list(region["bbox"]),

        "representation_status":
            "incomplete_operand_boundaries",

        "mathematical_semantics_assessed": False,

        "review_required": True,
        "mathematical_structure_verified": False,
        "scientifically_verified": False,
    })

    return node


# ============================================================
# PROVENANCE VALIDATION
# ============================================================

def validate_source_glyphs(value, page):

    if isinstance(value, dict):

        if "source_character_index" in value:

            index = value["source_character_index"]

            if type(index) is not int or not (
                0 <= index < len(page["characters"])
            ):
                raise ValueError("Invalid source glyph index.")

            original = page["characters"][index]

            for field in (
                "text",
                "font_name",
                "font_size",
                "bbox",
            ):

                if value[field] != original[field]:
                    raise ValueError("Source glyph mismatch.")

        for child in value.values():
            validate_source_glyphs(child, page)

    elif isinstance(value, list):

        for child in value:
            validate_source_glyphs(child, page)


# ============================================================
# COMPLETE DOCUMENT REPRESENTATION
# ============================================================

def represent_document_mathematics(original, regions):

    if original["source"] != regions["source"]:
        raise ValueError("Scientific document source mismatch.")

    page_map = {
        page["page_number"]: page
        for page in original["pages"]
    }

    if len(page_map) != len(original["pages"]):
        raise ValueError("Duplicate source page identity.")

    excluded = defaultdict(set)
    page_glyphs = {}

    seen_regions = set()

    for region in regions["regions"]:

        number = region["page_number"]

        if number not in page_map:
            raise ValueError("Unknown source page.")

        identity = region["region_id"]

        if identity in seen_regions:
            raise ValueError("Duplicate region identity.")

        seen_regions.add(identity)

        validate_source_glyphs(region, page_map[number])

        if "script_structure" not in region:
            continue

        structure = region["script_structure"]

        excluded[number].add(
            glyph_index(structure["base_glyph"])
        )

        for group in (
            structure["superscript_groups"]
            + structure["subscript_groups"]
        ):

            excluded[number].update(
                glyph_index(glyph)
                for glyph in group["source_glyphs"]
            )

    expressions = []

    for region in regions["regions"]:

        number = region["page_number"]

        if "script_structure" in region:

            if number not in page_glyphs:

                page_glyphs[number] = [

                    prepare_glyph(character, index)

                    for index, character in enumerate(
                        page_map[number]["characters"]
                    )

                    if character["text"].strip()
                ]

            expression = make_script_expression(
                region["script_structure"],
                page_glyphs[number],
                excluded[number],
            )

        else:

            expression = make_incomplete_expression(region)

        expression.update({
            "expression_id": len(expressions) + 1,
            "page_number": number,
            "source_region_id": region["region_id"],
            "source_region": deepcopy(region),
        })

        expressions.append(expression)

    return {
        "representation_version": REPRESENTATION_VERSION,

        "source": deepcopy(original["source"]),

        "source_region_version": regions["region_version"],

        "summary": {
            "expression_count": len(expressions),

            "latex_preview_count": sum(
                item["latex_preview"] is not None
                for item in expressions
            ),

            "expanded_numeric_base_count": sum(
                item.get("numeric_base_expanded", False)
                for item in expressions
            ),

            "node_type_distribution": dict(Counter(
                item["node_type"]
                for item in expressions
            )),

            "representation_status_distribution": dict(Counter(
                item["representation_status"]
                for item in expressions
            )),
        },

        "expressions": expressions,

        "complete_equations_reconstructed": False,
        "mathematical_structure_verified": False,
        "scientifically_verified": False,
    }

