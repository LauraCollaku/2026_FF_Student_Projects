"""Scientific mathematical candidate detection tests."""

import pytest

from src.cosmic_discovery.document_mathematics import (
    inspect_mathematical_glyph,
    inspect_mathematical_text,
    associate_page_glyphs,
    detect_document_mathematics,
)


def glyph(text, font="TimesNewRoman", x=100, y=100):

    return {

        "text": text,

        "font_name": font,

        "font_size": 12,

        "bbox": [x, y, x + 7, y + 12],

    }


@pytest.mark.parametrize(
    "text,font,expected",
    [

        ("α", "TimesNewRoman", "greek_symbol"),

        ("𝑅", "CambriaMath", "mathematical_unicode"),

        ("=", "TimesNewRoman", "mathematical_operator"),

        ("²", "TimesNewRoman", "unicode_script"),

        ("₀", "TimesNewRoman", "unicode_script"),

        ("x", "CambriaMath", "mathematical_font"),

        ("\uf073", "SymbolMT", "private_use_unicode"),

        ("\ufffd", "TimesNewRoman", "replacement_character"),

    ]
)
def test_glyph_signals(text, font, expected):

    assert expected in inspect_mathematical_glyph(

        glyph(text, font)

    )


def test_ordinary_character():

    assert inspect_mathematical_glyph(
        glyph("A")
    ) == []


@pytest.mark.parametrize(
    "text,expected",
    [

        ("44.09 ± 0.76", "numerical_uncertainty"),

        ("R = GM/c2", "equality_expression"),

        ("2.6×10-8", "scientific_notation_candidate"),

    ]
)
def test_text_signals(text, expected):

    assert expected in inspect_mathematical_text(
        text
    )


def test_ordinary_scientific_prose():

    assert inspect_mathematical_text(

        "The observations were conducted in 2016."

    ) == []


def make_reports():

    source = {"sha256": "a" * 64}

    original = {

        "source": dict(source),

        "parser_version": "1.0.0",

        "pages": [

            {

                "page_number": 1,

                "characters": [

                    glyph("R", "CambriaMath"),

                    glyph("=", x=115),

                    glyph("G", x=130),

                    glyph("g", "CambriaMath", x=107, y=115),

                ],

            },

        ],

    }

    line = {

        "text": "R = G",

        "locator": {

            "page_number": 1,

            "line_number": 1,

            "bbox": [95, 98, 145, 113],

            "source_word_indices": [0, 1, 2],

        },

        "layout_review_required": False,

    }

    paragraphs = {

        "source": dict(source),

        "paragraph_version": "1.0.0",

        "blocks": [

            {

                "block_id": 1,

                "block_type": "paragraph_candidate",

                "section_id": 2,

                "section_type": "theoretical_background",

                "document_part": "main_manuscript",

                "source_lines": [line],

            },

        ],

    }

    return original, paragraphs


def test_spatial_glyph_association():

    original, paragraphs = make_reports()

    associations, unmatched = associate_page_glyphs(

        original["pages"][0],

        paragraphs["blocks"][0]["source_lines"],

    )

    assert associations == {1: [0, 1, 2]}

    assert unmatched == [3]


def test_candidate_detection_and_context():

    result = detect_document_mathematics(
        *make_reports()
    )

    candidate = result["candidates"][0]

    assert candidate["candidate_type"] == (

        "mathematical_line_candidate"

    )

    assert candidate["section_type"] == (

        "theoretical_background"

    )

    assert candidate["block_id"] == 1

    assert candidate["source_text"] == "R = G"

    assert not candidate["scientifically_verified"]


def test_detached_glyph_preserved():

    result = detect_document_mathematics(
        *make_reports()
    )

    candidate = result["candidates"][1]

    assert candidate["candidate_type"] == (

        "unassigned_glyph_candidate"

    )

    assert candidate["source_text"] == "g"

    assert candidate["source_glyphs"][0][

        "source_character_index"

    ] == 3


def test_source_identity_mismatch():

    original, paragraphs = make_reports()

    paragraphs["source"]["sha256"] = "b" * 64

    with pytest.raises(
        ValueError,
        match="source mismatch"
    ):

        detect_document_mathematics(

            original,

            paragraphs,

        )


def test_duplicate_line_rejected():

    original, paragraphs = make_reports()

    lines = paragraphs["blocks"][0]["source_lines"]

    lines.append(lines[0])

    with pytest.raises(
        ValueError,
        match="Duplicate"
    ):

        detect_document_mathematics(

            original,

            paragraphs,

        )


def test_original_glyphs_remain_unchanged():

    original, paragraphs = make_reports()

    before = [

        dict(character)

        for character in original["pages"][0][
            "characters"
        ]

    ]

    detect_document_mathematics(
        original,
        paragraphs
    )

    assert original["pages"][0]["characters"] == before


def test_deterministic_detection():

    reports = make_reports()

    assert detect_document_mathematics(

        *reports

    ) == detect_document_mathematics(

        *reports

    )

