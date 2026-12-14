"""Regression tests for scientific mathematical regions."""

import pytest

from src.cosmic_discovery.document_math_regions import (
    prepare_glyph,
    normalize_vector_bar,
    assess_fraction_bar,
    detect_inline_regions,
    recognize_math_regions,
)


def glyph(text, index, x, y, font="CambriaMath"):

    return prepare_glyph({

        "text": text,

        "font_name": font,

        "font_size": 10,

        "bbox": [x, y, x + 6, y + 10],

    }, index)


def make_bar():

    return normalize_vector_bar({

        "x0": 100,

        "top": 120,

        "x1": 125,

        "bottom": 120.5,

    }, "rectangle", 0)


def test_valid_fraction_bar():

    bar = make_bar()

    assert bar["width"] == 25

    assert bar["height"] == 0.5


@pytest.mark.parametrize("width,height", [

    (2, 0),

    (300, 0),

    (25, 5),

    (25, -1),

])
def test_invalid_fraction_bars(width, height):

    assert normalize_vector_bar({

        "x0": 100,

        "top": 120,

        "x1": 100 + width,

        "bottom": 120 + height,

    }, "line", 0) is None


def test_graphical_fraction_candidate():

    result = assess_fraction_bar(

        make_bar(),

        [

            glyph("G", 0, 105, 107),

            glyph("M", 1, 112, 107),

            glyph("c", 2, 110, 125),

        ],

    )

    assert result["region_type"] == (
        "graphical_fraction_candidate"
    )

    assert len(result["numerator_glyph_candidates"]) == 2

    assert len(result["denominator_glyph_candidates"]) == 1

    assert result["review_required"]


def test_fraction_requires_both_sides():

    assert assess_fraction_bar(

        make_bar(),

        [glyph("G", 0, 105, 107)],

    ) is None


def test_distant_glyphs_rejected():

    assert assess_fraction_bar(

        make_bar(),

        [

            glyph("G", 0, 105, 50),

            glyph("c", 1, 110, 200),

        ],

    ) is None


def test_ordinary_table_rule_rejected():

    assert assess_fraction_bar(

        make_bar(),

        [

            glyph("A", 0, 105, 107, "TimesNewRoman"),

            glyph("B", 1, 110, 125, "TimesNewRoman"),

        ],

    ) is None


def candidate(text):

    return {

        "candidate_id": 1,

        "source_text": text,

        "source_glyphs": [

            glyph(character, index, 100 + index * 6, 100)[
                "source_glyph"
            ]

            for index, character in enumerate(text)

        ],

    }


def test_inline_division():

    regions = detect_inline_regions(candidate("GM/c"))

    assert len(regions) == 1

    assert regions[0]["region_type"] == (
        "inline_division_candidate"
    )

    assert not regions[0]["operand_boundaries_verified"]


def test_radical_candidate():

    regions = detect_inline_regions(candidate("√2.30"))

    assert len(regions) == 1

    assert regions[0]["region_type"] == "radical_candidate"


def test_ordinary_expression_without_operator():

    assert detect_inline_regions(candidate("GM")) == []


def test_incomplete_division_not_accepted():

    assert detect_inline_regions(candidate("/G")) == []


def test_source_mismatch():

    with pytest.raises(ValueError, match="source mismatch"):

        recognize_math_regions(

            {"source": {"sha256": "a"}},

            {"source": {"sha256": "b"}},

            {"source": {"sha256": "a"}},

            {},

        )


def test_empty_document():

    source = {"sha256": "a" * 64}

    result = recognize_math_regions(

        {"source": source, "pages": []},

        {"source": source, "candidates": []},

        {"source": source, "structures": []},

        {},

    )

    assert result["summary"]["region_count"] == 0

    assert not result["scientifically_verified"]

