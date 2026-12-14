"""Integration of complementary scientific document evidence."""

import re
import json

from copy import deepcopy
from hashlib import sha256
from pathlib import Path


EVIDENCE_VERSION = "1.0.0"

REPORT_FILES = {
    "pdf": "knowledge_package.json",
    "headings": "heading_candidates_v1.json",
    "latex": "latex_analysis_v1.json",
    "expanded": "latex_expanded_context_v1.json",
    "variables": "latex_variable_evidence_v1.json",
}

TOKEN_PATTERN = re.compile(
    r"\\[A-Za-z@]+|\\[^\n]|[^\s]"
)


class ScientificEvidenceError(RuntimeError):
    """Inconsistent or invalid scientific evidence."""


def require(condition, message):

    if not condition:
        raise ScientificEvidenceError(message)


def mathematical_tokens(latex):

    return TOKEN_PATTERN.findall(latex)


def contains_notation(expression, notation):
    """Identify exact token sequences, not mathematical equivalence."""

    expression_tokens = mathematical_tokens(expression)
    notation_tokens = mathematical_tokens(notation)

    if not notation_tokens:
        return False

    count = len(notation_tokens)

    return any(

        expression_tokens[index:index + count]
        == notation_tokens

        for index in range(
            len(expression_tokens) - count + 1
        )

    )


def source_line_distance(expression, candidate):

    start = expression["start_line"]
    end = expression["end_line"]

    line = candidate["start_line"]

    return max(
        start - line,
        line - end,
        0,
    )


def associate_definition_candidates(
    expression,
    definitions,
    *,
    maximum_line_distance=25,
):

    latex = expression["static_macro_expansion"][
        "expanded_latex"
    ]

    links = []

    for candidate in definitions:

        if candidate["source_file"] != expression["source_file"]:
            continue

        if (
            candidate["preceding_heading"]
            != expression["section"]
        ):
            continue

        distance = source_line_distance(
            expression,
            candidate,
        )

        if distance > maximum_line_distance:
            continue

        if not contains_notation(
            latex,
            candidate["latex"],
        ):
            continue

        definition = candidate["definition_candidate"]

        links.append({

            "inline_expression_id":
                candidate["inline_expression_id"],

            "notation": candidate["latex"],

            "definition_candidate":
                deepcopy(definition),

            "source_file": candidate["source_file"],

            "source_line": candidate["start_line"],

            "line_distance": distance,

            "association_method":
                "same_section_nearby_notation_match",

            "semantic_relationship_verified": False,

            "definition_approved": False,

            "review_required": True,
        })

    links.sort(
        key=lambda item: (
            item["line_distance"],
            item["source_line"],
        )
    )

    return links


def build_scientific_evidence(reports):

    pdf = reports["pdf"]
    headings = reports["headings"]
    latex = reports["latex"]
    expanded = reports["expanded"]
    variables = reports["variables"]

    # Verify publication identity across both branches.

    identifier = latex["source"][
        "versioned_identifier"
    ]

    require(
        pdf["source"]["versioned_identifier"] == identifier,
        "PDF and LaTeX publication versions differ.",
    )

    require(
        pdf["source"] == headings["source"],
        "PDF heading provenance mismatch.",
    )

    require(
        latex["source"]
        == expanded["source"]
        == variables["source"],
        "LaTeX source provenance mismatch.",
    )

    # Verify that expansion preserved original mathematics.

    originals = latex["display_expressions"]

    expressions = expanded["expression_packages"]

    require(
        len(originals) == len(expressions),
        "Mathematical expression inventory mismatch.",
    )

    seen = set()

    for original, expression in zip(
        originals,
        expressions,
    ):

        identity = expression["expression_id"]

        require(
            identity not in seen,
            "Duplicate mathematical expression.",
        )

        seen.add(identity)

        for field in (
            "expression_id",
            "source_file",
            "start_line",
            "end_line",
            "original_latex",
            "latex",
        ):

            require(
                original[field] == expression[field],
                f"Original expression mismatch: {field}",
            )

        require(
            expression["static_macro_expansion"][
                "original_latex"
            ] == original["latex"],
            "Macro expansion source mismatch.",
        )

    # Validate inline expression and definition identities.

    inline = variables["inline_expressions"]

    inline_index = {

        item["inline_expression_id"]: item

        for item in inline

    }

    require(
        len(inline_index) == len(inline),
        "Duplicate inline expression identity.",
    )

    definitions = variables[
        "variable_definition_candidates"
    ]

    definition_ids = set()

    for candidate in definitions:

        identity = candidate["inline_expression_id"]

        require(
            identity not in definition_ids,
            "Duplicate definition candidate.",
        )

        definition_ids.add(identity)

        require(
            inline_index.get(identity) == candidate,
            "Definition source mismatch.",
        )

        require(
            candidate["definition_candidate"] is not None,
            "Missing definition candidate.",
        )

    # Construct one evidence package per display-math block.

    packages = []

    for expression in expressions:

        links = associate_definition_candidates(
            expression,
            definitions,
        )

        packages.append({

            **deepcopy(expression),

            "linked_definition_candidates": links,

            "preferred_notation_source":
                "original_latex_manuscript",

            "pdf_page_alignment": None,

            "pdf_alignment_verified": False,

            "physical_interpretation_verified": False,

            "educational_content_approved": False,

            "scientifically_verified": False,

            "review_required": True,
        })

    linked_ids = {

        link["inline_expression_id"]

        for package in packages

        for link in package[
            "linked_definition_candidates"
        ]

    }

    return {

        "scientific_evidence_version":
            EVIDENCE_VERSION,

        "publication_identifier": identifier,

        "source_provenance": {

            "pdf": deepcopy(pdf["source"]),

            "latex": deepcopy(latex["source"]),
        },

        "summary": {

            "pdf_page_count":
                pdf["summary"]["page_count"],

            "pdf_mathematical_candidate_count":
                pdf["summary"][
                    "mathematical_evidence_package_count"
                ],

            "pdf_heading_candidate_count":
                len(headings["heading_candidates"]),

            "latex_heading_count":
                len(latex["headings"]),

            "display_expression_count":
                len(packages),

            "inline_expression_count":
                len(inline),

            "definition_candidate_count":
                len(definitions),

            "equations_with_definition_candidates":
                sum(
                    bool(item["linked_definition_candidates"])
                    for item in packages
                ),

            "unique_linked_definition_candidates":
                len(linked_ids),

            "definition_association_count":
                sum(
                    len(item["linked_definition_candidates"])
                    for item in packages
                ),

            "verified_variable_definitions": 0,

            "verified_physical_interpretations": 0,

            "verified_pdf_equation_alignments": 0,
        },

        "scientific_headings":
            deepcopy(latex["headings"]),

        "pdf_heading_candidates":
            deepcopy(headings["heading_candidates"]),

        "mathematical_evidence_packages":
            packages,

        "inline_expression_inventory":
            deepcopy(inline),

        "variable_definition_candidates":
            deepcopy(definitions),

        "pdf_evidence_summary":
            deepcopy(pdf["summary"]),

        "scientific_policy": {

            "original_source_preserved": True,

            "definition_matching_is_heuristic": True,

            "definition_candidates_require_review": True,

            "mathematical_equivalence_verified": False,

            "pdf_equation_alignment_performed": False,

            "scientific_content_automatically_approved": False,
        },

        "scientifically_verified": False,

        "review_required": True,

        "network_requests_performed": 0,

        "ai_requests_performed": 0,
    }


def load_scientific_evidence(directory):

    directory = Path(directory)

    reports = {}
    provenance = {}

    for name, filename in REPORT_FILES.items():

        path = directory / filename

        content = path.read_bytes()

        reports[name] = json.loads(content)

        provenance[name] = {

            "filename": filename,

            "sha256": sha256(content).hexdigest(),

            "byte_count": len(content),
        }

    evidence = build_scientific_evidence(reports)

    evidence["input_report_provenance"] = provenance

    return evidence
