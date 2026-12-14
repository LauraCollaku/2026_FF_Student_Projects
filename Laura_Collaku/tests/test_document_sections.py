"""Scientific section recognition regression tests."""

import pytest

from src.cosmic_discovery.document_sections import (
    recognize_heading,
    recognize_inline_heading,
    recognize_document_sections,
    is_unrecognized_heading_candidate,
)


@pytest.mark.parametrize(

    "heading,expected",

    [

        ("Abstract", "abstract"),

        ("1. Introduction", "introduction"),

        ("2.1 Methods", "methodology"),

        ("Results and Discussion",
         "results_and_discussion"),

        ("References:", "references"),

        ("Additional References for the Methods section:",
         "references"),

        ("Supplementary Materials for",
         "supplementary_materials"),

        ("Observations and data reduction",
         "data_reduction"),

        ("Polarization analysis",
         "data_analysis"),

        ("Comparisons with model simulations",
         "model_comparison"),

    ]

)
def test_recognized_heading(heading, expected):

    assert recognize_heading(heading) == expected


@pytest.mark.parametrize(

    "text",

    [

        "",

        "The results are discussed below.",

        "Our methods are based on previous observations.",

        "Supplementary Figure 1. Effective area.",

        "References to previous observations",

    ]

)
def test_false_heading_rejected(text):

    assert recognize_heading(text) is None


def test_inline_data_availability():

    result = recognize_inline_heading(

        "Data availability: Available upon request."

    )

    assert result["section_type"] == "data_availability"

    assert result["inline_content"] == (
        "Available upon request."
    )


def test_arbitrary_colon_not_heading():

    assert recognize_inline_heading(

        "Polarization: an important physical effect."

    ) is None


def make_line(number, text, page_number=1):

    return {

        "page_number": page_number,

        "line_number": number,

        "text": text,

        "bbox": [
            50,
            number * 20,
            500,
            number * 20 + 12,
        ],

        "words": [

            {"source_word_index": number - 1}

        ],

    }


def make_documents(texts):

    source = {
        "sha256": "a" * 64
    }

    layout = {

        "source": source,

        "layout_version": "1.0.0",

        "pages": [

            {

                "page_number": 1,

                "layout_assessment": {

                    "layout_type":
                        "single_column_candidate"

                },

                "lines": [

                    make_line(number, text)

                    for number, text in enumerate(
                        texts,
                        start=1
                    )

                ],

            }

        ],

    }

    original = {

        "source": dict(source),

        "pages": [

            {

                "page_number": 1,

                "characters": [],

            }

        ],

    }

    return layout, original


def test_section_organization():

    documents = make_documents([

        "Scientific paper title",

        "Introduction",

        "Introduction content.",

        "Methods",

        "Experimental procedure.",

        "Results",

        "Measured quantities.",

        "References:",

        "Reference entry.",

    ])

    result = recognize_document_sections(
        *documents
    )

    assert [

        section["section_type"]

        for section in result["sections"]

    ] == [

        "unclassified",

        "introduction",

        "methodology",

        "results",

        "references",

    ]

    assert result["summary"][
        "preserved_line_count"
    ] == 9

    assert not result["scientifically_verified"]


def test_supplementary_context_preserved():

    documents = make_documents([

        "Introduction",

        "Main manuscript.",

        "Supplementary Materials for",

        "Introduction",

        "Supplementary discussion.",

    ])

    result = recognize_document_sections(
        *documents
    )

    introductions = [

        section

        for section in result["sections"]

        if section["section_type"] == "introduction"

    ]

    assert len(introductions) == 2

    assert introductions[0]["document_part"] == (
        "main_manuscript"
    )

    assert introductions[1]["document_part"] == (
        "supplementary_materials"
    )


def test_complex_layout_not_automatically_classified():

    layout, original = make_documents([

        "Introduction",

        "Methods",

    ])

    layout["pages"][0]["layout_assessment"][
        "layout_type"
    ] = "possible_multicolumn_or_tabular"

    result = recognize_document_sections(

        layout,

        original,

    )

    assert result["summary"][
        "recognized_heading_count"
    ] == 0

    assert all(

        line["layout_review_required"]

        for section in result["sections"]

        for line in section["lines"]

    )


def test_unknown_bold_heading_candidate():

    assert is_unrecognized_heading_candidate(

        {"text": "Calibration of the polarimeter"},

        {"bold_fraction": 0.95},

    )


def test_figure_caption_not_heading():

    assert not is_unrecognized_heading_candidate(

        {"text": "Supplementary Figure 1"},

        {"bold_fraction": 1.0},

    )


def test_source_identity_mismatch():

    layout, original = make_documents([
        "Introduction"
    ])

    original["source"]["sha256"] = "b" * 64

    with pytest.raises(
        ValueError,
        match="source mismatch"
    ):

        recognize_document_sections(
            layout,
            original
        )


def test_deterministic_recognition():

    documents = make_documents([

        "Introduction",

        "Methods",

        "Results",

    ])

    assert recognize_document_sections(
        *documents
    ) == recognize_document_sections(
        *documents
    )

