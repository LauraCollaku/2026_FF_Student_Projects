"""Regression tests for mathematical symbol interpretation."""

from copy import deepcopy

import pytest

from src.cosmic_discovery.document_symbols import (
    interpret_character,
    interpret_glyph,
    interpret_document_symbols,
    normalize_font_name,
)


@pytest.mark.parametrize(
    "original,expected",
    [
        ("𝑅", "R"),
        ("𝐺", "G"),
        ("𝜒", "χ"),
        ("𝝈", "σ"),
        ("𝚷", "Π"),
        ("𝟐", "2"),
        ("ℝ", "R"),
        ("ℏ", "ħ"),
    ]
)
def test_styled_mathematical_characters(original, expected):

    result = interpret_character(original)

    assert result["interpreted_character"] == expected

    assert result["character"] == original

    assert result["mathematical_style"]

    assert not result["semantic_meaning_verified"]


@pytest.mark.parametrize(
    "original,expected,role",
    [
        ("²", "2", "superscript"),
        ("³", "3", "superscript"),
        ("₀", "0", "subscript"),
        ("₁", "1", "subscript"),
        ("⁻", "−", "superscript"),
    ]
)
def test_explicit_unicode_scripts(original, expected, role):

    result = interpret_character(original)

    assert result["interpreted_character"] == expected

    assert result["script_role"] == role


@pytest.mark.parametrize(
    "original,expected",
    [
        ("\uf073", "σ"),
        ("\uf066", "φ"),
        ("\uf0b0", "°"),
    ]
)
def test_symbol_font_candidates(original, expected):

    result = interpret_character(
        original,
        "SymbolMT"
    )

    assert result["interpreted_character"] == expected

    assert result["review_required"]

    assert result["interpretation_status"] == (
        "font_mapping_candidate"
    )


def test_subset_font_normalization():

    assert normalize_font_name(
        "ABCDEF+SymbolMT"
    ) == "symbolmt"

    result = interpret_character(
        "\uf073",
        "ABCDEF+SymbolMT"
    )

    assert result["interpreted_character"] == "σ"


def test_private_use_not_guessed_in_other_font():

    result = interpret_character(
        "\uf073",
        "UnknownFont"
    )

    assert result["interpreted_character"] is None

    assert result["review_required"]


def test_unknown_private_use_character():

    result = interpret_character(
        "\uf8ff",
        "SymbolMT"
    )

    assert result["interpretation_status"] == (
        "unresolved"
    )


def test_replacement_character():

    result = interpret_character("\ufffd")

    assert result["interpreted_character"] is None

    assert result["review_required"]


@pytest.mark.parametrize(
    "character",
    ["α", "ϕ", "φ", "±", "∑", "=", "°", "−"]
)
def test_original_symbols_preserved(character):

    result = interpret_character(character)

    assert result["interpreted_character"] == character

    assert result["character"] == character


@pytest.mark.parametrize(
    "value",
    [None, "", "ab", 123]
)
def test_invalid_character(value):

    with pytest.raises(ValueError):

        interpret_character(value)


def make_glyph():

    return {

        "source_character_index": 0,

        "text": "𝑅",

        "font_name": "CambriaMath",

        "font_size": 12,

        "bbox": [100, 100, 107, 112],

        "signals": ["mathematical_unicode"],

    }


def test_original_glyph_preserved():

    glyph = make_glyph()

    original = deepcopy(glyph)

    result = interpret_glyph(glyph)

    assert result["source_glyph"] == original

    assert glyph == original

    assert result["interpreted_text"] == "R"


def test_multicharacter_glyph():

    glyph = make_glyph()

    glyph["text"] = "𝑅²"

    result = interpret_glyph(glyph)

    assert result["interpreted_text"] == "R2"

    assert result["character_interpretations"][1][
        "script_role"
    ] == "superscript"


def make_report():

    return {

        "source": {"sha256": "a" * 64},

        "mathematics_version": "1.0.0",

        "candidates": [

            {

                "candidate_id": 1,

                "page_number": 28,

                "source_glyphs": [make_glyph()],

            },

        ],

    }


def test_document_symbol_interpretation():

    report = make_report()

    before = deepcopy(report)

    result = interpret_document_symbols(report)

    assert result["summary"]["preserved_glyph_count"] == 1

    assert report == before

    assert not result["scientifically_verified"]


def test_duplicate_glyph_rejected():

    report = make_report()

    report["candidates"].append(
        deepcopy(report["candidates"][0])
    )

    with pytest.raises(
        ValueError,
        match="Duplicate source glyph"
    ):

        interpret_document_symbols(report)


def test_deterministic_interpretation():

    report = make_report()

    assert interpret_document_symbols(report) == (
        interpret_document_symbols(report)
    )

