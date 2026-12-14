"""Page-level scientific PDF text and spatial extraction."""

import io
import json
import math
import os
import tempfile

from hashlib import sha256
from pathlib import Path
from importlib.metadata import version

import pdfplumber

from .document_retrieval import (
    DEFAULT_CACHE,
    document_directory,
    read_cached_document,
    validate_pdf_bytes,
)


PARSER_VERSION = "1.0.0"

MAX_PAGES = 300

MAX_PAGE_CHARACTERS = 200_000

MAX_TOTAL_CHARACTERS = 1_000_000

MAX_PAGE_DIMENSION = 5000

DEFAULT_ANALYSIS_ROOT = Path(
    "results/scientific_document_analysis"
)


class DocumentParsingError(ValueError):
    """Invalid or unsupported scientific document structure."""


# ============================================================
# SPATIAL COORDINATE VALIDATION
# ============================================================


def numeric_coordinate(value):

    number = float(value)

    if not math.isfinite(number):

        raise DocumentParsingError(
            "Non-finite document coordinate."
        )

    return number


def extract_bounding_box(element):
    """Preserve coordinates in PDF points."""

    bbox = [

        numeric_coordinate(element[field])

        for field in (
            "x0",
            "top",
            "x1",
            "bottom",
        )

    ]

    if bbox[2] < bbox[0] or bbox[3] < bbox[1]:

        raise DocumentParsingError(
            "Invalid document bounding box."
        )

    return bbox


# ============================================================
# INDIVIDUAL SCIENTIFIC CHARACTERS
# ============================================================


def extract_character(character):
    """Preserve glyph properties for later mathematical analysis."""

    return {

        "text": character["text"],

        "font_name": character.get("fontname"),

        "font_size": numeric_coordinate(
            character["size"]
        ),

        "upright": bool(
            character.get("upright", True)
        ),

        "bbox": extract_bounding_box(
            character
        ),

    }


# ============================================================
# SCIENTIFIC WORD EXTRACTION
# ============================================================


def extract_word(word):

    return {

        "text": word["text"],

        "bbox": extract_bounding_box(word),

    }


# ============================================================
# INDIVIDUAL PAGE ANALYSIS
# ============================================================


def parse_scientific_page(page):

    width = numeric_coordinate(page.width)

    height = numeric_coordinate(page.height)

    if not (
        0 < width <= MAX_PAGE_DIMENSION
        and 0 < height <= MAX_PAGE_DIMENSION
    ):

        raise DocumentParsingError(
            "Unsupported scientific page dimensions."
        )

    if len(page.chars) > MAX_PAGE_CHARACTERS:

        raise DocumentParsingError(
            "Page character limit exceeded."
        )

    characters = [

        extract_character(character)

        for character in page.chars

    ]

    words = [

        extract_word(word)

        for word in page.extract_words()

    ]

    text = page.extract_text(
        layout=False
    ) or ""

    return {

        "page_number": page.page_number,

        "width": width,

        "height": height,

        "page_bbox": [
            numeric_coordinate(value)
            for value in page.bbox
        ],

        "rotation": page.rotation,

        "coordinate_system": (
            "pdfplumber_x0_top_x1_bottom"
        ),

        "coordinate_unit": "PDF points",

        "text": text,

        "character_count": len(characters),

        "word_count": len(words),

        "characters": characters,

        "words": words,

        "graphical_objects": {

            "image_count": len(page.images),

            "line_count": len(page.lines),

            "rectangle_count": len(page.rects),

            "curve_count": len(page.curves),

        },

        "text_layer_available": bool(
            text.strip()
        ),

        "reading_order_verified": False,

        "mathematical_structure_verified": False,

    }


# ============================================================
# COMPLETE SCIENTIFIC DOCUMENT ANALYSIS
# ============================================================


def parse_cached_scientific_document(
    identifier,
    *,
    cache_root=DEFAULT_CACHE
):
    """Analyze the exact bytes of a cached scientific PDF."""

    directory = document_directory(
        cache_root,
        identifier
    )

    cached = read_cached_document(
        directory,
        identifier
    )

    manifest = cached["manifest"]

    content = Path(
        cached["pdf_path"]
    ).read_bytes()

    validate_pdf_bytes(content)

    fingerprint = sha256(
        content
    ).hexdigest()

    if fingerprint != manifest["sha256"]:

        raise DocumentParsingError(
            "Document changed before parsing."
        )

    pages = []

    total_characters = 0

    with pdfplumber.open(
        io.BytesIO(content)
    ) as document:

        if not 1 <= len(document.pages) <= MAX_PAGES:

            raise DocumentParsingError(
                "Unsupported document page count."
            )

        for page in document.pages:

            parsed = parse_scientific_page(page)

            total_characters += parsed[
                "character_count"
            ]

            if total_characters > MAX_TOTAL_CHARACTERS:

                raise DocumentParsingError(
                    "Document character limit exceeded."
                )

            pages.append(parsed)

            page.close()

    return {

        "parser_version": PARSER_VERSION,

        "parser_engine": "pdfplumber",

        "parser_engine_version": version(
            "pdfplumber"
        ),

        "source": {

            "provider": "arxiv",

            "versioned_identifier": identifier,

            "sha256": fingerprint,

            "byte_count": len(content),

            "retrieval_url":
                manifest["retrieval_url"],

        },

        "summary": {

            "page_count": len(pages),

            "character_count": total_characters,

            "word_count": sum(
                page["word_count"]
                for page in pages
            ),

            "pages_with_text": sum(
                page["text_layer_available"]
                for page in pages
            ),

            "embedded_image_count": sum(
                page["graphical_objects"]["image_count"]
                for page in pages
            ),

        },

        "pages": pages,

        "reading_order_verified": False,

        "equations_extracted": False,

        "scientifically_verified": False,

    }


# ============================================================
# PERSISTENT LOCAL ANALYSIS OUTPUT
# ============================================================


def save_document_analysis(
    report,
    *,
    output_root=DEFAULT_ANALYSIS_ROOT
):
    """Store versioned analysis without overwriting existing results."""

    source = report["source"]

    identifier = source[
        "versioned_identifier"
    ].replace("/", "__")

    directory = Path(output_root) / identifier

    directory.mkdir(
        parents=True,
        exist_ok=True
    )

    filename = (

        f"pages_{source['sha256']}_"

        f"v{report['parser_version']}_"

        f"pdfplumber-{report['parser_engine_version']}.json"

    )

    output = directory / filename

    serialized = json.dumps(

        report,

        ensure_ascii=False,

        indent=2,

        sort_keys=True,

        allow_nan=False,

    )

    with tempfile.NamedTemporaryFile(

        mode="w",

        encoding="utf-8",

        dir=directory,

        delete=False,

    ) as temporary:

        temporary_path = Path(
            temporary.name
        )

        temporary.write(serialized)

        temporary.flush()

        os.fsync(temporary.fileno())

    try:

        try:

            os.link(
                temporary_path,
                output
            )

        except FileExistsError:

            if output.read_text(
                encoding="utf-8"
            ) != serialized:

                raise DocumentParsingError(
                    "Existing analysis differs."
                )

    finally:

        temporary_path.unlink(
            missing_ok=True
        )

    return output

