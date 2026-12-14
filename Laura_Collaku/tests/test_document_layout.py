"""Tests for scientific spatial text reconstruction."""

from src.cosmic_discovery.document_layout import (
    reconstruct_text_lines,
    assess_page_layout,
    inspect_special_glyphs,
)


def word(text, x, y):

    return {

        "text": text,

        "bbox": [
            x,
            y,
            x + 20,
            y + 10
        ],

    }


def page(words):

    return {

        "page_number": 1,

        "page_bbox": [0, 0, 600, 800],

        "words": words,

        "characters": [],

    }


def test_spatial_line_order():

    document_page = page([

        word("world", 130, 100),

        word("second", 100, 120),

        word("Hello", 100, 100),

    ])

    lines = reconstruct_text_lines(
        document_page
    )

    assert [
        line["text"]
        for line in lines
    ] == ["Hello world", "second"]


def test_no_word_loss_or_duplication():

    document_page = page([

        word("a", 100, 100),

        word("b", 130, 100),

        word("c", 100, 120),

    ])

    lines = reconstruct_text_lines(
        document_page
    )

    indices = [

        word["source_word_index"]

        for line in lines

        for word in line["words"]

    ]

    assert sorted(indices) == [0, 1, 2]


def test_empty_page():

    document_page = page([])

    lines = reconstruct_text_lines(
        document_page
    )

    assert not lines

    result = assess_page_layout(
        document_page,
        lines
    )

    assert result["layout_type"] == "no_text_layer"


def test_multicolumn_candidate():

    words = []

    for row in range(10):

        y = 100 + row * 20

        for x in (
            50, 80, 110,
            350, 380, 410
        ):

            words.append(
                word("text", x, y)
            )

    document_page = page(words)

    lines = reconstruct_text_lines(
        document_page
    )

    result = assess_page_layout(
        document_page,
        lines
    )

    assert result["layout_type"] == (
        "possible_multicolumn_or_tabular"
    )

    assert not result["reading_order_verified"]


def test_single_column_candidate():

    words = []

    for row in range(10):

        for x in range(60, 540, 30):

            words.append(
                word("text", x, 100 + row * 20)
            )

    document_page = page(words)

    result = assess_page_layout(

        document_page,

        reconstruct_text_lines(document_page),

    )

    assert result["layout_type"] == (
        "single_column_candidate"
    )


def test_special_glyph_preserved():

    document_page = page([])

    document_page["characters"] = [

        {

            "text": "\uf073",

            "font_name": "SymbolMT",

            "font_size": 12,

            "bbox": [100, 100, 110, 112],

        }

    ]

    result = inspect_special_glyphs(
        document_page
    )

    assert result["private_use_glyph_count"] == 1

    assert result["mathematical_font_glyph_count"] == 1

    assert result["glyph_candidates"][0]["text"] == (
        "\uf073"
    )


def test_reconstruction_is_deterministic():

    document_page = page([

        word("physics", 100, 100),

        word("astronomy", 200, 120),

    ])

    assert reconstruct_text_lines(
        document_page
    ) == reconstruct_text_lines(
        document_page
    )

