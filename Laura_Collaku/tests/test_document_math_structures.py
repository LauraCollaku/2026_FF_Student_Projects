"""Tests for compound mathematical script structures."""

from copy import deepcopy

import pytest

from src.cosmic_discovery.document_math_structures import (
    recognize_compound_structures,
)


def glyph(text, index, x, top, size):

    return {

        "interpreted_text": text,

        "source_glyph": {

            "source_character_index": index,

            "text": text,

            "font_size": size,

            "bbox": [
                x,
                top,
                x + size * 0.6,
                top + size,
            ],

        },

    }


def relationship(
    number,
    script,
    *,
    base=None,
    role="superscript",
    page=1,
    status="proposed_attachment"
):

    if base is None:

        base = glyph("7", 0, 100, 100, 12)

    return {

        "relationship_id": number,

        "page_number": page,

        "relationship_type": role,

        "base_glyph": base,

        "script_glyph": script,

        "attachment_status": status,

    }


def report(relationships):

    return {

        "source": {"sha256": "a" * 64},

        "script_recognition_version": "1.0.0",

        "relationships": relationships,

    }


def test_single_script():

    result = recognize_compound_structures(

        report([

            relationship(
                1,
                glyph("2", 1, 108, 96, 8)
            ),

        ])

    )

    assert result["structures"][0][
        "notation_preview"
    ] == "7^{2}"


def test_compound_exponent():

    result = recognize_compound_structures(

        report([

            relationship(
                1,
                glyph("8", 2, 113, 96, 8)
            ),

            relationship(
                2,
                glyph("−", 1, 108, 96, 8)
            ),

        ])

    )

    structure = result["structures"][0]

    assert structure["notation_preview"] == "7^{−8}"

    assert structure["superscript_groups"][0][
        "glyph_count"
    ] == 2

    assert result["summary"][
        "preserved_relationship_count"
    ] == 2


def test_stacked_uncertainty_candidate():

    result = recognize_compound_structures(

        report([

            relationship(
                1,
                glyph("+", 1, 108, 96, 8)
            ),

            relationship(
                2,
                glyph("6", 2, 113, 96, 8)
            ),

            relationship(
                3,
                glyph("−", 3, 108, 108, 8),
                role="subscript"
            ),

            relationship(
                4,
                glyph("5", 4, 113, 108, 8),
                role="subscript"
            ),

        ])

    )

    structure = result["structures"][0]

    assert structure["notation_preview"] == (

        "7^{+6}_{−5}"

    )

    assert structure["possible_asymmetric_uncertainty"]

    assert structure["review_required"]

    assert not structure["scientifically_verified"]


def test_distant_scripts_not_merged():

    result = recognize_compound_structures(

        report([

            relationship(
                1,
                glyph("−", 1, 108, 96, 8)
            ),

            relationship(
                2,
                glyph("8", 2, 140, 96, 8)
            ),

        ])

    )

    structure = result["structures"][0]

    assert len(structure["superscript_groups"]) == 2

    assert structure["notation_preview"] is None


def test_different_vertical_levels_not_merged():

    result = recognize_compound_structures(

        report([

            relationship(
                1,
                glyph("2", 1, 108, 96, 8)
            ),

            relationship(
                2,
                glyph("3", 2, 113, 88, 8)
            ),

        ])

    )

    assert len(

        result["structures"][0]["superscript_groups"]

    ) == 2


def test_different_pages_not_merged():

    result = recognize_compound_structures(

        report([

            relationship(
                1,
                glyph("2", 1, 108, 96, 8),
                page=1
            ),

            relationship(
                2,
                glyph("3", 1, 108, 96, 8),
                page=2
            ),

        ])

    )

    assert result["summary"]["structure_count"] == 2


def test_different_bases_not_merged():

    result = recognize_compound_structures(

        report([

            relationship(
                1,
                glyph("2", 1, 108, 96, 8)
            ),

            relationship(
                2,
                glyph("3", 3, 208, 96, 8),
                base=glyph("c", 2, 200, 100, 12)
            ),

        ])

    )

    assert result["summary"]["structure_count"] == 2


def test_ambiguous_attachment_preserved():

    result = recognize_compound_structures(

        report([

            relationship(
                1,
                glyph("2", 1, 108, 96, 8),
                status="ambiguous_attachment"
            ),

        ])

    )

    assert result["structures"][0][
        "ambiguous_attachment_present"
    ]


def test_duplicate_relationship_rejected():

    item = relationship(
        1,
        glyph("2", 1, 108, 96, 8)
    )

    with pytest.raises(
        ValueError,
        match="Duplicate source relationship"
    ):

        recognize_compound_structures(

            report([item, item])

        )


def test_duplicate_script_rejected():

    script = glyph("2", 1, 108, 96, 8)

    with pytest.raises(
        ValueError,
        match="Duplicate script glyph"
    ):

        recognize_compound_structures(

            report([

                relationship(1, script),

                relationship(2, script),

            ])

        )


def test_empty_report():

    result = recognize_compound_structures(

        report([])

    )

    assert result["summary"]["structure_count"] == 0


def test_deterministic_and_nonmutating():

    original = report([

        relationship(
            1,
            glyph("2", 1, 108, 96, 8)
        ),

    ])

    before = deepcopy(original)

    first = recognize_compound_structures(original)

    second = recognize_compound_structures(original)

    assert first == second

    assert original == before

