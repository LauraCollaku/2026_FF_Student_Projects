"""Regression tests for spatial mathematical scripts."""

from copy import deepcopy

import pytest

from src.cosmic_discovery.document_scripts import (
    prepare_glyph,
    assess_script_relationship,
    detect_page_scripts,
)


def character(text, x, top, size, font="CambriaMath"):

    return {

        "text": text,

        "font_name": font,

        "font_size": size,

        "bbox": [
            x,
            top,
            x + size * 0.6,
            top + size,
        ],

    }


def glyph(text, x, top, size, index, font="CambriaMath"):

    return prepare_glyph(

        character(text, x, top, size, font),

        index,

    )


def test_spatial_superscript():

    base = glyph("c", 100, 100, 12, 0)

    script = glyph("2", 108, 96, 8, 1)

    result = assess_script_relationship(base, script)

    assert result["relationship_type"] == "superscript"

    assert result["review_required"]

    assert not result["mathematical_structure_verified"]


def test_spatial_subscript():

    base = glyph("R", 100, 100, 12, 0)

    script = glyph("g", 108, 108, 8, 1)

    result = assess_script_relationship(base, script)

    assert result["relationship_type"] == "subscript"


def test_same_baseline_not_script():

    base = glyph("G", 100, 100, 12, 0)

    adjacent = glyph("M", 108, 100, 12, 1)

    assert assess_script_relationship(
        base, adjacent
    ) is None


def test_distant_character_rejected():

    base = glyph("R", 100, 100, 12, 0)

    script = glyph("g", 300, 108, 8, 1)

    assert assess_script_relationship(
        base, script
    ) is None


def test_distant_vertical_character_rejected():

    base = glyph("R", 100, 100, 12, 0)

    script = glyph("g", 108, 160, 8, 1)

    assert assess_script_relationship(
        base, script
    ) is None


def test_explicit_unicode_superscript():

    base = glyph("c", 100, 100, 12, 0)

    script = glyph("²", 108, 100, 12, 1)

    result = assess_script_relationship(base, script)

    assert result["relationship_type"] == "superscript"

    assert result["recognition_method"] == (
        "explicit_unicode_script_and_proximity"
    )


def test_explicit_unicode_subscript():

    base = glyph("R", 100, 100, 12, 0)

    script = glyph("₀", 108, 100, 12, 1)

    result = assess_script_relationship(base, script)

    assert result["relationship_type"] == "subscript"


def test_conflicting_script_geometry_rejected():

    base = glyph("R", 100, 100, 12, 0)

    script = glyph("²", 108, 108, 8, 1)

    assert assess_script_relationship(
        base, script
    ) is None


def test_ordinary_text_without_math_context():

    base = glyph("A", 100, 100, 12, 0, "TimesNewRoman")

    script = glyph("1", 108, 96, 8, 1, "TimesNewRoman")

    assert assess_script_relationship(
        base, script
    ) is None


def test_operator_not_base():

    base = glyph("=", 100, 100, 12, 0)

    script = glyph("2", 108, 96, 8, 1)

    assert assess_script_relationship(
        base, script
    ) is None


def test_unresolved_script_not_guessed():

    base = glyph("R", 100, 100, 12, 0)

    script = glyph("\uf8ff", 108, 108, 8, 1)

    assert assess_script_relationship(
        base, script
    ) is None


def test_no_self_attachment():

    base = glyph("R", 100, 100, 12, 0)

    assert assess_script_relationship(
        base, base
    ) is None


def test_detached_subscript_detected():

    page = {

        "page_number": 28,

        "characters": [

            character("R", 100, 100, 12),

            character("g", 108, 108, 8),

        ],

    }

    # Only the base is in the earlier candidate context.

    result = detect_page_scripts(page, {0})

    assert len(result) == 1

    assert result[0]["relationship_type"] == "subscript"

    assert result[0]["script_glyph"][
        "source_glyph"
    ]["source_character_index"] == 1


def test_ambiguous_attachment_retained():

    page = {

        "page_number": 1,

        "characters": [

            character("R", 100, 100, 12),

            character("M", 100.5, 100, 12),

            character("g", 108, 108, 8),

        ],

    }

    result = detect_page_scripts(
        page,
        {0, 1, 2}
    )

    assert result[0]["attachment_status"] == (
        "ambiguous_attachment"
    )

    assert result[0]["alternative_base_count"] == 1


def test_original_page_preserved():

    page = {

        "page_number": 28,

        "characters": [

            character("R", 100, 100, 12),

            character("g", 108, 108, 8),

        ],

    }

    before = deepcopy(page)

    first = detect_page_scripts(page, {0, 1})

    second = detect_page_scripts(page, {0, 1})

    assert first == second

    assert page == before


def test_empty_page():

    assert detect_page_scripts(

        {"page_number": 1, "characters": []},

        set(),

    ) == []

