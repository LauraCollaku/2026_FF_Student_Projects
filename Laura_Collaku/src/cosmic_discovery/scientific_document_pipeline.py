"""Unified scientific document analysis pipeline."""

import io

from hashlib import sha256
from pathlib import Path

import pdfplumber

from .document_retrieval import (
    document_directory,
    read_cached_document,
    validate_pdf_bytes,
)

from .document_parsing import (
    DEFAULT_CACHE,
    parse_cached_scientific_document,
)

from .document_layout import reconstruct_document_layout
from .document_sections import recognize_document_sections

from .document_paragraphs import (
    reconstruct_scientific_paragraphs,
)

from .document_mathematics import detect_document_mathematics
from .document_symbols import interpret_document_symbols
from .document_scripts import detect_document_scripts

from .document_math_structures import (
    recognize_compound_structures,
)

from .document_math_regions import (
    extract_vector_bars,
    recognize_math_regions,
)

from .document_math_representation import (
    represent_document_mathematics,
)

from .document_math_context import (
    build_mathematical_context,
)


PIPELINE_VERSION = "1.0.0"


class ScientificDocumentPipelineError(RuntimeError):
    """Invalid scientific document analysis."""


def extract_document_vectors(
    identifier,
    original,
    *,
    cache_root=DEFAULT_CACHE,
):
    """Extract vector candidates from the exact parsed PDF."""

    directory = document_directory(
        cache_root,
        identifier,
    )

    cached = read_cached_document(
        directory,
        identifier,
    )

    content = Path(cached["pdf_path"]).read_bytes()

    validate_pdf_bytes(content)

    fingerprint = sha256(content).hexdigest()

    if fingerprint != original["source"]["sha256"]:
        raise ScientificDocumentPipelineError(
            "PDF changed between text and vector extraction."
        )

    vector_pages = {}

    with pdfplumber.open(io.BytesIO(content)) as document:

        for page in document.pages:

            vector_pages[page.page_number] = (
                extract_vector_bars(page)
            )

            page.close()

    expected_pages = {
        page["page_number"]
        for page in original["pages"]
    }

    if set(vector_pages) != expected_pages:
        raise ScientificDocumentPipelineError(
            "Vector page inventory mismatch."
        )

    return vector_pages


def analyze_scientific_document(
    identifier,
    *,
    cache_root=DEFAULT_CACHE,
):
    """Analyze a cached scientific PDF without network access."""

    original = parse_cached_scientific_document(
        identifier,
        cache_root=cache_root,
    )

    layout = reconstruct_document_layout(original)

    sections = recognize_document_sections(
        layout,
        original,
    )

    paragraphs = reconstruct_scientific_paragraphs(
        sections
    )

    mathematics = detect_document_mathematics(
        original,
        paragraphs,
    )

    symbols = interpret_document_symbols(mathematics)

    scripts = detect_document_scripts(
        original,
        symbols,
    )

    structures = recognize_compound_structures(scripts)

    vector_pages = extract_document_vectors(
        identifier,
        original,
        cache_root=cache_root,
    )

    regions = recognize_math_regions(
        original,
        mathematics,
        structures,
        vector_pages,
    )

    representations = represent_document_mathematics(
        original,
        regions,
    )

    context = build_mathematical_context(
        representations,
        paragraphs,
    )

    reports = {
        "document_parsing": original,
        "layout_reconstruction": layout,
        "section_recognition": sections,
        "paragraph_reconstruction": paragraphs,
        "mathematical_detection": mathematics,
        "symbol_interpretation": symbols,
        "script_recognition": scripts,
        "compound_structures": structures,
        "mathematical_regions": regions,
        "mathematical_representation": representations,
        "mathematical_context": context,
    }

    for name, report in reports.items():

        if report["source"] != original["source"]:
            raise ScientificDocumentPipelineError(
                f"Source mismatch in stage: {name}"
            )

    return {
        "pipeline_version": PIPELINE_VERSION,
        "source": original["source"],

        "summary": {
            "completed_stages": len(reports),

            "page_count": len(original["pages"]),

            "section_count": len(sections["sections"]),

            "paragraph_block_count": len(paragraphs["blocks"]),

            "mathematical_candidate_count": len(
                mathematics["candidates"]
            ),

            "compound_structure_count": len(
                structures["structures"]
            ),

            "mathematical_region_count": len(
                regions["regions"]
            ),

            "mathematical_expression_count": len(
                representations["expressions"]
            ),

            "latex_preview_count":
                representations["summary"]["latex_preview_count"],

            "mathematical_evidence_package_count": len(
                context["evidence_packages"]
            ),

            "physical_interpretations_verified": 0,
        },

        "stage_summaries": {
            name: report.get("summary", {})
            for name, report in reports.items()
        },

        "sections": sections["sections"],

        "paragraphs": paragraphs["blocks"],

        "mathematical_representations":
            representations["expressions"],

        "mathematical_evidence_packages":
            context["evidence_packages"],

        "scientific_policy": {
            "extracted_content_requires_review": True,
            "latex_previews_may_be_incomplete": True,
            "spatial_association_is_not_physical_interpretation": True,
            "source_provenance_required": True,
            "invented_equations_prohibited": True,
        },

        "complete_equations_reconstructed": False,
        "mathematical_structure_verified": False,
        "scientifically_verified": False,
        "review_required": True,
        "network_requests_performed": 0,
        "ai_requests_performed": 0,
    }
