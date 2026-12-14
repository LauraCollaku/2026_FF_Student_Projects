"""Scientific paragraph reconstruction tests."""

import pytest

from src.cosmic_discovery.document_paragraphs import (
    recognize_caption,
    reconstruct_scientific_paragraphs,
)


def make_line(
    number,
    text,
    top,
    *,
    page=1,
    role="unclassified_line",
    review=False
):

    return {

        "text": text,

        "locator": {

            "page_number": page,

            "line_number": number,

            "bbox": [
                60,
                top,
                500,
                top + 12,
            ],

            "source_word_indices": [
                number - 1
            ],

        },

        "line_role": role,

        "inline_content": None,

        "layout_review_required": review,

    }


def make_report(lines, section_type="results"):

    return {

        "source": {
            "sha256": "a" * 64
        },

        "section_recognition_version": "1.0.0",

        "sections": [

            {

                "section_id": 1,

                "section_type": section_type,

                "heading": "Results",

                "document_part": "main_manuscript",

                "lines": lines,

            },

        ],

    }


@pytest.mark.parametrize(
    "text,kind,namespace,number",
    [

        (
            "Figure 1. Experimental results.",
            "figure_caption",
            "main",
            "1",
        ),

        (
            "Supplementary Figure 12. Model.",
            "figure_caption",
            "supplementary",
            "12",
        ),

        (
            "Supplementary Table 1. Measurements.",
            "table_caption",
            "supplementary",
            "1",
        ),

        (
            "Extended Data Figure 2: Observations.",
            "figure_caption",
            "extended_data",
            "2",
        ),

    ]
)
def test_caption_recognition(
    text,
    kind,
    namespace,
    number
):

    result = recognize_caption(text)

    assert result["caption_type"] == kind

    assert result["caption_namespace"] == namespace

    assert result["caption_number"] == number


@pytest.mark.parametrize(
    "text",
    [

        "As shown in Figure 1.",

        "Figure 2 shows the observations.",

        "The table summarizes the results.",

    ]
)
def test_false_caption_rejected(text):

    assert recognize_caption(text) is None


def test_continuous_paragraph():

    report = make_report([

        make_line(1, "First line", 100),

        make_line(2, "Second line", 114),

    ])

    result = reconstruct_scientific_paragraphs(
        report
    )

    assert result["summary"]["block_count"] == 1

    assert result["blocks"][0]["text"] == (

        "First line\nSecond line"

    )


def test_vertical_gap_separates_paragraphs():

    report = make_report([

        make_line(1, "First paragraph", 100),

        make_line(2, "Second paragraph", 145),

    ])

    result = reconstruct_scientific_paragraphs(
        report
    )

    assert result["summary"]["block_count"] == 2


def test_page_boundary_preserved():

    report = make_report([

        make_line(1, "First page", 100),

        make_line(
            1,
            "Second page",
            100,
            page=2
        ),

    ])

    result = reconstruct_scientific_paragraphs(
        report
    )

    assert result["summary"]["block_count"] == 2


def test_caption_continuation():

    report = make_report([

        make_line(
            1,
            "Figure 1. Experimental data.",
            100
        ),

        make_line(
            2,
            "The error bars indicate uncertainty.",
            114
        ),

    ])

    result = reconstruct_scientific_paragraphs(
        report
    )

    block = result["blocks"][0]

    assert block["block_type"] == "figure_caption"

    assert block["line_count"] == 2


def test_separate_reference_entries():

    report = make_report(

        [

            make_line(1, "1. First reference.", 100),

            make_line(2, "Journal information.", 114),

            make_line(3, "2. Second reference.", 128),

        ],

        section_type="references",

    )

    result = reconstruct_scientific_paragraphs(
        report
    )

    assert result["summary"][
        "reference_entry_candidate_count"
    ] == 2

    assert result["blocks"][0]["line_count"] == 2


def test_heading_kept_separate():

    report = make_report([

        make_line(
            1,
            "Results",
            100,
            role="heading"
        ),

        make_line(
            2,
            "Experimental measurements.",
            114
        ),

    ])

    result = reconstruct_scientific_paragraphs(
        report
    )

    assert result["blocks"][0]["block_type"] == (
        "section_heading"
    )

    assert result["summary"]["block_count"] == 2


def test_ambiguous_layout_preserved():

    report = make_report([

        make_line(
            1,
            "Ambiguous scientific text.",
            100,
            review=True
        ),

    ])

    result = reconstruct_scientific_paragraphs(
        report
    )

    assert result["blocks"][0]["block_type"] == (
        "ambiguous_layout"
    )

    assert result["summary"][
        "layout_review_block_count"
    ] == 1


def test_numeric_line_not_deleted():

    report = make_report([

        make_line(1, "Scientific text.", 100),

        make_line(2, "28", 700),

    ])

    result = reconstruct_scientific_paragraphs(
        report
    )

    assert result["blocks"][1]["block_type"] == (
        "standalone_numeric"
    )

    assert result["blocks"][1]["text"] == "28"


def test_exact_line_preservation():

    lines = [

        make_line(1, "Scientific text.", 100),

        make_line(2, "Continuation.", 114),

        make_line(3, "New paragraph.", 145),

    ]

    result = reconstruct_scientific_paragraphs(
        make_report(lines)
    )

    reconstructed = [

        line

        for block in result["blocks"]

        for line in block["source_lines"]

    ]

    assert reconstructed == lines

    assert not result["scientifically_verified"]


def test_empty_document():

    report = make_report([])

    result = reconstruct_scientific_paragraphs(
        report
    )

    assert result["summary"]["block_count"] == 0


def test_duplicate_source_identity_rejected():

    line = make_line(1, "Scientific text.", 100)

    with pytest.raises(
        ValueError,
        match="Duplicate source line"
    ):

        reconstruct_scientific_paragraphs(
            make_report([line, line])
        )


def test_deterministic_reconstruction():

    report = make_report([

        make_line(1, "Scientific text.", 100),

        make_line(2, "Continuation.", 114),

    ])

    assert reconstruct_scientific_paragraphs(
        report
    ) == reconstruct_scientific_paragraphs(
        report
    )

