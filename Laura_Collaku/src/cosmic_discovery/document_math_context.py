"""Scientific context association for mathematical expressions."""

from collections import Counter, defaultdict
from copy import deepcopy


CONTEXT_VERSION = "1.0.0"


# ============================================================
# SOURCE GLYPH IDENTIFICATION
# ============================================================

def collect_expression_glyphs(expression):

    kind = expression["node_type"]

    if kind == "scripted_expression_candidate":

        glyphs = list(expression["base"]["source_glyphs"])

        for group in (
            expression["superscript_groups"]
            + expression["subscript_groups"]
        ):
            glyphs.extend(group["source_glyphs"])

    elif kind == "fraction_candidate":

        glyphs = (
            expression["numerator_glyph_candidates"]
            + expression["denominator_glyph_candidates"]
        )

    elif kind in (
        "inline_division_candidate",
        "radical_candidate",
    ):

        glyphs = [
            expression["operator_glyph"],
            *expression["neighboring_glyphs"],
        ]

    else:

        raise ValueError(f"Unknown expression type: {kind}")

    unique = {}

    for glyph in glyphs:

        index = glyph["source_glyph"]["source_character_index"]

        if index in unique and unique[index] != glyph:
            raise ValueError("Inconsistent source glyph.")

        unique[index] = glyph

    return list(unique.values())


def glyph_center(glyph):

    x0, top, x1, bottom = glyph["source_glyph"]["bbox"]

    return (
        (x0 + x1) / 2,
        (top + bottom) / 2,
    )


def glyph_in_line(glyph, line):

    x, y = glyph_center(glyph)

    x0, top, x1, bottom = line["locator"]["bbox"]

    return x0 <= x <= x1 and top <= y <= bottom


# ============================================================
# CANDIDATE PHYSICAL VARIABLES
# ============================================================

def identify_variable_candidates(glyphs):

    candidates = []

    for glyph in glyphs:

        text = glyph["interpreted_text"]

        if not text or len(text) != 1 or not text.isalpha():
            continue

        candidates.append({

            "symbol": text,

            "original_character":
                glyph["source_glyph"]["text"],

            "source_character_index":
                glyph["source_glyph"]["source_character_index"],

            "bbox":
                deepcopy(glyph["source_glyph"]["bbox"]),

            "character_interpretations":
                deepcopy(glyph["character_interpretations"]),

            "physical_quantity": None,

            "physical_definition": None,

            "physical_unit": None,

            "dimensional_formula": None,

            "interpretation_status":
                "scientific_context_required",

            "scientifically_verified": False,

        })

    return candidates


# ============================================================
# SCIENTIFIC SOURCE CONTEXT
# ============================================================

def associate_expression_context(
    expression,
    page_blocks,
):

    glyphs = collect_expression_glyphs(expression)

    region = expression["source_region"]

    explicit_locator = region.get("source_line_locator")

    matches = []

    explicit_locator_found = False

    for block in page_blocks:

        matched_lines = []

        matched_glyph_indices = set()

        direct_match = False

        for line in block["source_lines"]:

            indices = [

                glyph["source_glyph"]["source_character_index"]

                for glyph in glyphs

                if glyph_in_line(glyph, line)

            ]

            locator_match = (

                explicit_locator is not None

                and line["locator"] == explicit_locator

            )

            if locator_match:

                direct_match = True

                explicit_locator_found = True

            if not indices and not locator_match:
                continue

            matched_glyph_indices.update(indices)

            matched_lines.append({

                "text": line["text"],

                "locator": deepcopy(line["locator"]),

                "matched_character_indices": sorted(indices),

                "explicit_source_locator_match": locator_match,

            })

        if not matched_lines:
            continue

        matches.append({

            "block_id": block["block_id"],

            "block_type": block["block_type"],

            "section_id": block["section_id"],

            "section_type": block["section_type"],

            "section_heading": block["section_heading"],

            "document_part": block["document_part"],

            "page_number": block["page_number"],

            "bbox": deepcopy(block["bbox"]),

            "text": block["text"],

            "matched_lines": matched_lines,

            "matched_glyph_count": len(matched_glyph_indices),

            "explicit_source_locator_match": direct_match,

            "layout_review_required":
                block["layout_review_required"],

        })

    if explicit_locator is not None and not explicit_locator_found:

        raise ValueError(
            "Explicit mathematical source locator not found."
        )

    matches.sort(

        key=lambda item: (

            not item["explicit_source_locator_match"],

            -item["matched_glyph_count"],

            item["block_id"],

        )

    )

    primary = None

    if matches:

        best = matches[0]

        best_rank = (

            best["explicit_source_locator_match"],

            best["matched_glyph_count"],

        )

        equally_ranked = [

            item

            for item in matches

            if (

                item["explicit_source_locator_match"],

                item["matched_glyph_count"],

            ) == best_rank

        ]

        if len(equally_ranked) == 1:

            primary = best["block_id"]

    if not matches:

        status = "source_context_unresolved"

    elif primary is None:

        status = "ambiguous_source_context"

    else:

        status = "primary_context_candidate_available"

    return {

        "context_status": status,

        "primary_block_id": primary,

        "matched_blocks": matches,

        "variable_candidates":
            identify_variable_candidates(glyphs),

        "source_character_indices": sorted(

            glyph["source_glyph"]["source_character_index"]

            for glyph in glyphs

        ),

        "context_association_verified": False,

        "physical_interpretation_assessed": False,

    }


# ============================================================
# NEIGHBORING SCIENTIFIC CONTEXT
# ============================================================

def neighboring_context(blocks, matched_ids):

    neighbors = {}

    for index, block in enumerate(blocks):

        if block["block_id"] not in matched_ids:
            continue

        for neighbor_index in (index - 1, index + 1):

            if not 0 <= neighbor_index < len(blocks):
                continue

            neighbor = blocks[neighbor_index]

            if neighbor["block_id"] in matched_ids:
                continue

            if neighbor["section_id"] != block["section_id"]:
                continue

            if neighbor["page_number"] != block["page_number"]:
                continue

            if neighbor["block_type"] not in (

                "paragraph_candidate",

                "inline_section_content",

            ):
                continue

            neighbors[neighbor["block_id"]] = {

                "block_id": neighbor["block_id"],

                "page_number": neighbor["page_number"],

                "section_id": neighbor["section_id"],

                "text": neighbor["text"],

                "bbox": deepcopy(neighbor["bbox"]),

                "association_type":
                    "neighboring_context_not_direct_evidence",

            }

    return [

        neighbors[key]

        for key in sorted(neighbors)

    ]


# ============================================================
# DOCUMENT-LEVEL SCIENTIFIC EVIDENCE PACKAGES
# ============================================================

def build_mathematical_context(representations, paragraphs):

    if representations["source"] != paragraphs["source"]:

        raise ValueError("Scientific document source mismatch.")

    page_blocks = defaultdict(list)

    seen_blocks = set()

    for block in paragraphs["blocks"]:

        identity = block["block_id"]

        if identity in seen_blocks:
            raise ValueError("Duplicate scientific block identity.")

        seen_blocks.add(identity)

        page_blocks[block["page_number"]].append(block)

    packages = []

    seen_expressions = set()

    for expression in representations["expressions"]:

        expression_id = expression["expression_id"]

        if expression_id in seen_expressions:

            raise ValueError("Duplicate mathematical expression.")

        seen_expressions.add(expression_id)

        page_number = expression["page_number"]

        blocks = page_blocks.get(page_number, [])

        context = associate_expression_context(
            expression,
            blocks,
        )

        matched_ids = {

            block["block_id"]

            for block in context["matched_blocks"]

        }

        packages.append({

            "evidence_package_id": len(packages) + 1,

            "source_expression_id": expression_id,

            "source_region_id":
                expression["source_region_id"],

            "page_number": page_number,

            "expression_bbox": deepcopy(expression["bbox"]),

            "node_type": expression["node_type"],

            "latex_preview": expression["latex_preview"],

            "representation_status":
                expression["representation_status"],

            **context,

            "neighboring_context":
                neighboring_context(blocks, matched_ids),

            "review_required": True,

            "mathematical_structure_verified": False,

            "scientifically_verified": False,

        })

    return {

        "context_version": CONTEXT_VERSION,

        "source": deepcopy(representations["source"]),

        "source_representation_version":
            representations["representation_version"],

        "source_paragraph_version":
            paragraphs["paragraph_version"],

        "summary": {

            "evidence_package_count": len(packages),

            "context_status_distribution": dict(Counter(

                package["context_status"]

                for package in packages

            )),

            "variable_candidate_occurrence_count": sum(

                len(package["variable_candidates"])

                for package in packages

            ),

            "packages_with_latex_previews": sum(

                package["latex_preview"] is not None

                for package in packages

            ),

            "physical_interpretations_verified": 0,

        },

        "evidence_packages": packages,

        "physical_interpretation_assessed": False,

        "mathematical_structure_verified": False,

        "scientifically_verified": False,

    }

