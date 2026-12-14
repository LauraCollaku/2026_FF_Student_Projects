"""Scientific mathematical context association tests."""

from copy import deepcopy

import pytest

from src.cosmic_discovery.document_math_regions import prepare_glyph

from src.cosmic_discovery.document_math_context import (
    associate_expression_context,
    build_mathematical_context,
)


def make_glyph():

    return prepare_glyph({

        "text": "𝑅",

        "font_name": "CambriaMath",

        "font_size": 12,

        "bbox": [100, 100, 107, 112],

    }, 0)


def make_block():

    locator = {

        "page_number": 28,

        "line_number": 1,

        "bbox": [60, 98, 500, 114],

        "source_word_indices": [0, 1, 2],

    }

    return {

        "block_id": 1,

        "block_type": "paragraph_candidate",

        "section_id": 2,

        "section_type": "methods",

        "section_heading": "Methods",

        "document_part": "main_manuscript",

        "page_number": 28,

        "bbox": [60, 98, 500, 114],

        "text": "R denotes the gravitational radius.",

        "layout_review_required": False,

        "source_lines": [{

            "text": "R denotes the gravitational radius.",

            "locator": locator,

        }],

    }


def make_expression():

    return {

        "expression_id": 1,

        "source_region_id": 1,

        "page_number": 28,

        "bbox": [100, 100, 107, 112],

        "node_type": "scripted_expression_candidate",

        "base": {

            "source_glyphs": [make_glyph()],

        },

        "superscript_groups": [],

        "subscript_groups": [],

        "latex_preview": "R",

        "representation_status":
            "notation_preview_available",

        "source_region": {},

    }


def make_reports():

    source = {"sha256": "a" * 64}

    return (

        {

            "source": dict(source),

            "representation_version": "1.0.0",

            "expressions": [make_expression()],

        },

        {

            "source": dict(source),

            "paragraph_version": "1.0.0",

            "blocks": [make_block()],

        },

    )


def test_geometric_context_association():

    result = associate_expression_context(

        make_expression(),

        [make_block()],

    )

    assert result["primary_block_id"] == 1

    assert result["matched_blocks"][0][
        "matched_glyph_count"
    ] == 1


def test_variable_meaning_not_invented():

    result = associate_expression_context(

        make_expression(),

        [make_block()],

    )

    candidate = result["variable_candidates"][0]

    assert candidate["symbol"] == "R"

    assert candidate["physical_quantity"] is None

    assert candidate["physical_unit"] is None

    assert not candidate["scientifically_verified"]


def test_missing_context():

    result = associate_expression_context(

        make_expression(),

        [],

    )

    assert result["primary_block_id"] is None

    assert result["context_status"] == (
        "source_context_unresolved"
    )


def test_ambiguous_context_preserved():

    first = make_block()

    second = deepcopy(first)

    second["block_id"] = 2

    result = associate_expression_context(

        make_expression(),

        [first, second],

    )

    assert result["primary_block_id"] is None

    assert len(result["matched_blocks"]) == 2

    assert result["context_status"] == (
        "ambiguous_source_context"
    )


def test_explicit_locator_preserved():

    block = make_block()

    expression = make_expression()

    expression["source_region"]["source_line_locator"] = (
        block["source_lines"][0]["locator"]
    )

    result = associate_expression_context(

        expression,

        [block],

    )

    assert result["matched_blocks"][0][
        "explicit_source_locator_match"
    ]


def test_invalid_explicit_locator_rejected():

    expression = make_expression()

    expression["source_region"]["source_line_locator"] = {
        "page_number": 99
    }

    with pytest.raises(ValueError, match="locator not found"):

        associate_expression_context(

            expression,

            [make_block()],

        )


def test_document_evidence_package():

    result = build_mathematical_context(*make_reports())

    assert result["summary"]["evidence_package_count"] == 1

    assert result["summary"][
        "physical_interpretations_verified"
    ] == 0

    assert not result["scientifically_verified"]


def test_source_mismatch():

    representations, paragraphs = make_reports()

    paragraphs["source"]["sha256"] = "b" * 64

    with pytest.raises(ValueError, match="source mismatch"):

        build_mathematical_context(
            representations,
            paragraphs,
        )


def test_neighboring_context_separate_from_evidence():

    representations, paragraphs = make_reports()

    neighbor = make_block()

    neighbor["block_id"] = 2

    neighbor["text"] = "Additional scientific context."

    neighbor["bbox"] = [60, 150, 500, 164]

    neighbor["source_lines"][0]["locator"]["bbox"] = (
        neighbor["bbox"]
    )

    paragraphs["blocks"].append(neighbor)

    result = build_mathematical_context(
        representations,
        paragraphs,
    )

    package = result["evidence_packages"][0]

    assert len(package["matched_blocks"]) == 1

    assert package["neighboring_context"][0]["block_id"] == 2

    assert package["neighboring_context"][0][
        "association_type"
    ] == "neighboring_context_not_direct_evidence"


def test_duplicate_expression_rejected():

    representations, paragraphs = make_reports()

    representations["expressions"].append(make_expression())

    with pytest.raises(ValueError, match="Duplicate"):

        build_mathematical_context(
            representations,
            paragraphs,
        )


def test_deterministic_and_nonmutating():

    reports = make_reports()

    before = deepcopy(reports)

    assert build_mathematical_context(*reports) == (
        build_mathematical_context(*reports)
    )

    assert reports == before

