"""Tests for structured mathematical representations."""

from copy import deepcopy

import pytest

from src.cosmic_discovery.document_math_regions import prepare_glyph

from src.cosmic_discovery.document_math_representation import (
    glyphs_to_latex,
    expand_numeric_base,
    make_script_expression,
    make_incomplete_expression,
    represent_document_mathematics,
)


def glyph(text, index, x, y=100, size=12, font="CambriaMath"):

    return prepare_glyph({
        "text": text,
        "font_name": font,
        "font_size": size,
        "bbox": [x, y, x + size / 2, y + size],
    }, index)


def structure(base, upper=(), lower=()):

    def groups(items):
        return [{
            "source_glyphs": list(items),
        }] if items else []

    return {
        "base_glyph": base,
        "superscript_groups": groups(upper),
        "subscript_groups": groups(lower),
        "ambiguous_attachment_present": False,
        "possible_asymmetric_uncertainty": False,
    }


def test_gravitational_radius_subscript():

    base = glyph("𝑅", 0, 100)

    result = make_script_expression(
        structure(base, lower=[
            glyph("g", 1, 106, 108, 8),
        ]),
        [base],
        set(),
    )

    assert result["latex_preview"] == "R_{g}"


def test_chi_squared():

    base = glyph("𝜒", 0, 100)

    result = make_script_expression(
        structure(base, upper=[
            glyph("2", 1, 106, 96, 8),
        ]),
        [base],
        set(),
    )

    assert result["latex_preview"] == r"\chi^{2}"


def test_numeric_base_expansion():

    one = glyph("1", 0, 100)
    zero = glyph("0", 1, 106)

    result = expand_numeric_base(
        zero,
        [one, zero],
        set(),
    )

    assert [
        item["interpreted_text"]
        for item in result
    ] == ["1", "0"]


def test_scientific_notation():

    one = glyph("1", 0, 100)
    zero = glyph("0", 1, 106)

    result = make_script_expression(
        structure(zero, upper=[
            glyph("−", 2, 112, 96, 8),
            glyph("8", 3, 116, 96, 8),
        ]),
        [one, zero],
        set(),
    )

    assert result["latex_preview"] == "10^{-8}"
    assert result["numeric_base_expanded"]


def test_decimal_base_expansion():

    glyphs = [
        glyph("1", 0, 100),
        glyph(".", 1, 106),
        glyph("5", 2, 112),
    ]

    result = expand_numeric_base(
        glyphs[-1], glyphs, set()
    )

    assert "".join(
        item["interpreted_text"] for item in result
    ) == "1.5"


def test_distant_numbers_not_merged():

    first = glyph("1", 0, 50)
    last = glyph("0", 1, 106)

    assert expand_numeric_base(
        last, [first, last], set()
    ) == [last]


def test_excluded_glyph_not_reused():

    first = glyph("1", 0, 100)
    last = glyph("0", 1, 106)

    assert expand_numeric_base(
        last, [first, last], {0}
    ) == [last]


def test_different_baselines_not_merged():

    first = glyph("1", 0, 100, 80)
    last = glyph("0", 1, 106, 100)

    assert expand_numeric_base(
        last, [first, last], set()
    ) == [last]


def test_ambiguous_numeric_predecessors_not_merged():

    first = glyph("1", 0, 100)
    second = glyph("2", 1, 100.1)
    last = glyph("0", 2, 106)

    assert expand_numeric_base(
        last, [first, second, last], set()
    ) == [last]


def test_mathematical_bold_preserved():

    assert glyphs_to_latex([
        glyph("𝐑", 0, 100)
    ]) == r"\mathbf{R}"


def test_unsupported_style_not_silently_removed():

    assert glyphs_to_latex([
        glyph("𝔄", 0, 100)
    ]) is None


def test_unverified_font_mapping_not_rendered():

    assert glyphs_to_latex([
        glyph("\uf073", 0, 100, font="SymbolMT")
    ]) is None


def test_ambiguous_script_not_rendered():

    base = glyph("R", 0, 100)

    item = structure(
        base,
        lower=[glyph("g", 1, 106, 108, 8)],
    )

    item["ambiguous_attachment_present"] = True

    result = make_script_expression(
        item, [base], set()
    )

    assert result["latex_preview"] is None


def test_incomplete_radical_not_rendered():

    result = make_incomplete_expression({
        "region_type": "radical_candidate",
        "operator_glyph": glyph("√", 0, 100),
        "neighboring_glyphs": [glyph("2", 1, 106)],
        "bbox": [100, 100, 112, 112],
    })

    assert result["latex_preview"] is None

    assert result["representation_status"] == (
        "incomplete_operand_boundaries"
    )


def test_stacked_uncertainty_not_interpreted_as_power():

    base = glyph("7", 0, 100)

    item = structure(
        base,
        upper=[
            glyph("+", 1, 106, 96, 8),
            glyph("6", 2, 110, 96, 8),
        ],
        lower=[
            glyph("−", 3, 106, 108, 8),
            glyph("5", 4, 110, 108, 8),
        ],
    )

    item["possible_asymmetric_uncertainty"] = True

    result = make_script_expression(
        item, [base], set()
    )

    assert result["latex_preview"] == "7^{+6}_{-5}"

    assert result["possible_asymmetric_uncertainty"]

    assert not result["mathematical_semantics_assessed"]


def test_original_structure_preserved():

    base = glyph("R", 0, 100)

    item = structure(
        base,
        lower=[glyph("g", 1, 106, 108, 8)],
    )

    before = deepcopy(item)

    make_script_expression(item, [base], set())

    assert item == before


def test_source_mismatch():

    with pytest.raises(ValueError, match="source mismatch"):

        represent_document_mathematics(
            {"source": {"sha256": "a"}},
            {"source": {"sha256": "b"}},
        )


def test_empty_document():

    source = {"sha256": "a" * 64}

    result = represent_document_mathematics(
        {"source": source, "pages": []},
        {
            "source": source,
            "region_version": "1.0.0",
            "regions": [],
        },
    )

    assert result["summary"]["expression_count"] == 0
    assert not result["scientifically_verified"]

