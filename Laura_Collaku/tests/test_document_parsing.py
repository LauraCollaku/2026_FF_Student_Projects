"""Regression tests for scientific spatial extraction."""

import pytest

from src.cosmic_discovery.document_parsing import (
    DocumentParsingError,
    extract_bounding_box,
    extract_character,
    extract_word,
    numeric_coordinate,
    save_document_analysis,
)


def test_bounding_box():

    assert extract_bounding_box({

        "x0": 10,

        "top": 20,

        "x1": 30,

        "bottom": 40,

    }) == [10, 20, 30, 40]


def test_character_information_preserved():

    result = extract_character({

        "text": "α",

        "fontname": "MathematicalFont",

        "size": 10,

        "upright": True,

        "x0": 100,

        "top": 200,

        "x1": 107,

        "bottom": 210,

    })

    assert result["text"] == "α"

    assert result["font_size"] == 10

    assert result["font_name"] == "MathematicalFont"

    assert result["bbox"] == [100, 200, 107, 210]


def test_word_coordinates_preserved():

    result = extract_word({

        "text": "polarization",

        "x0": 10,

        "top": 20,

        "x1": 80,

        "bottom": 30,

    })

    assert result["text"] == "polarization"

    assert result["bbox"] == [10, 20, 80, 30]


@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ]
)
def test_nonfinite_coordinates_rejected(value):

    with pytest.raises(DocumentParsingError):

        numeric_coordinate(value)


def test_inverted_bounding_box_rejected():

    with pytest.raises(DocumentParsingError):

        extract_bounding_box({

            "x0": 30,

            "top": 20,

            "x1": 10,

            "bottom": 40,

        })


def test_analysis_storage_is_idempotent(tmp_path):

    report = {

        "source": {

            "versioned_identifier": "1812.09907v1",

            "sha256": "a" * 64,

        },

        "parser_version": "1.0.0",

        "parser_engine_version": "test",

        "pages": [],

    }

    first = save_document_analysis(
        report,
        output_root=tmp_path
    )

    second = save_document_analysis(
        report,
        output_root=tmp_path
    )

    assert first == second

    report["pages"] = [{"page_number": 1}]

    with pytest.raises(DocumentParsingError):

        save_document_analysis(
            report,
            output_root=tmp_path
        )

