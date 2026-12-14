"""Quality control and selection of multi-publication evidence."""

import re
import json

from copy import deepcopy
from collections import Counter
from pathlib import Path
from hashlib import sha256

from .document_latex import (
    load_latex_sources,
    mask_nonsemantic_text,
)

from .document_latex_context import (
    get_expression_spans,
)


EVIDENCE_VERSION = "1.0.0"


TABLE_ENVIRONMENTS = {
    "table",
    "tabular",
    "tabularx",
    "deluxetable",
    "longtable",
    "threeparttable",
}


EDUCATIONAL_THEMES = {
    "relativistic_ray_tracing": (
        "geodesic",
        "ray tracing",
        "ray-tracing",
        "redshift",
        "relativistic",
        "specific intensity",
    ),

    "continuum_fitting": (
        "continuum fitting",
        "continuum-fitting",
        "spin measurement",
        "isco",
        "inner disc radius",
        "disc continuum",
    ),

    "spectral_hardening": (
        "colour correction",
        "color correction",
        "spectral hardening",
        "f_{\\rm col}",
        "blackbody",
        "photosphere",
    ),

    "statistical_inference": (
        "probability",
        "uncertainty",
        "uncertainties",
        "distribution",
        "change of variables",
        "measurement sensitivity",
        "integral transform",
    ),

    "model_assumptions": (
        "novikov",
        "thorne",
        "magnetization",
        "grmhd",
        "model-dependent",
        "systematic",
    ),

    "spin_and_jets": (
        "jet power",
        "transient jet",
        "spin",
        "jet efficiency",
    ),
}


class MultipublicationEvidenceError(RuntimeError):
    """Invalid scientific evidence inventory."""


def require(condition, message):

    if not condition:
        raise MultipublicationEvidenceError(message)


def find_table_spans(text):

    masked = mask_nonsemantic_text(text)

    pattern = re.compile(
        r"\\(begin|end)\s*\{([A-Za-z]+\*?)\}"
    )

    stack = []
    spans = []

    for match in pattern.finditer(masked):

        action, environment = match.groups()

        if environment.rstrip("*") not in TABLE_ENVIRONMENTS:
            continue

        if action == "begin":

            stack.append((
                environment,
                match.start(),
            ))

        else:

            require(
                bool(stack),
                "Unmatched table environment.",
            )

            opened, start = stack.pop()

            require(
                opened == environment,
                "Mismatched table environment.",
            )

            spans.append((
                start,
                match.end(),
                environment,
            ))

    require(
        not stack,
        "Unclosed table environment.",
    )

    return spans


def audit_expression(expression, span, table_spans):

    start, end = span

    reasons = []

    for table_start, table_end, environment in table_spans:

        if start < table_end and end > table_start:

            reasons.append(
                "overlaps_table_environment:" + environment
            )

    latex = expression["latex"]

    if expression["environment"] == "double_dollar_display":

        if re.search(r"(?<!\\)\$", latex):

            reasons.append(
                "unexpected_internal_math_delimiter"
            )

    if not latex.strip():

        reasons.append("empty_mathematical_content")

    return {

        "status": (

            "quarantined"

            if reasons

            else "candidate_available_for_review"
        ),

        "quality_flags": sorted(set(reasons)),

        "scientifically_verified": False,

        "review_required": True,
    }


def match_theme(text, keywords):

    normalized = text.casefold()

    return [
        keyword
        for keyword in keywords
        if keyword.casefold() in normalized
    ]


def load_report(path):

    content = Path(path).read_bytes()

    return json.loads(content), sha256(content).hexdigest()


def build_publication_inventory(
    latex_path,
    context_path,
    variable_path,
):

    latex, latex_hash = load_report(latex_path)

    context, context_hash = load_report(context_path)

    variables, variable_hash = load_report(variable_path)

    require(
        latex["source"]
        == context["source"]
        == variables["source"],
        "Scientific report provenance mismatch.",
    )

    identifier = latex["source"]["versioned_identifier"]

    manifest, files = load_latex_sources(identifier)

    require(
        manifest["sha256"]
        == latex["source"]["archive_sha256"],
        "Original scientific source mismatch.",
    )

    manuscript = latex["source"]["main_manuscript"]

    raw = files[manuscript]

    expressions = latex["display_expressions"]

    packages = context["expression_packages"]

    require(
        len(expressions) == len(packages),
        "Expression inventory mismatch.",
    )

    spans = get_expression_spans(expressions, raw)

    table_spans = find_table_spans(raw)

    inventory = []

    for original, package, span in zip(
        expressions,
        packages,
        spans,
    ):

        require(
            original["expression_id"]
            == package["expression_id"],
            "Expression identity mismatch.",
        )

        require(
            original["original_latex"]
            == package["original_latex"],
            "Original mathematics mismatch.",
        )

        quality = audit_expression(
            original,
            span,
            table_spans,
        )

        expanded = package.get(
            "static_macro_expansion"
        )

        inventory.append({

            "evidence_id": (
                f"{identifier}:E{original['expression_id']}"
            ),

            "publication_identifier": identifier,

            "expression_id": original["expression_id"],

            "environment": original["environment"],

            "source_file": manuscript,

            "start_line": original["start_line"],

            "end_line": original["end_line"],

            "scientific_section": package["section"],

            "original_latex": original["original_latex"],

            "latex": original["latex"],

            "static_macro_expansion": deepcopy(expanded),

            "custom_macro_dependencies": deepcopy(
                package["custom_macro_dependencies"]
            ),

            "preceding_context":
                package["preceding_source_context"],

            "following_context":
                package["following_source_context"],

            "quality_assessment": quality,
        })

    headings = deepcopy(latex["headings"])

    for heading in headings:

        heading["publication_identifier"] = identifier

        heading["evidence_id"] = (
            f"{identifier}:H{heading['heading_id']}"
        )

    return {

        "publication_identifier": identifier,

        "source": deepcopy(latex["source"]),

        "report_fingerprints": {
            "latex": latex_hash,
            "context": context_hash,
            "variables": variable_hash,
        },

        "summary": {
            "heading_count": len(headings),

            "display_expression_count": len(inventory),

            "inline_expression_count":
                variables["summary"]["inline_expression_count"],

            "definition_candidate_count":
                variables["summary"]["definition_candidate_count"],

            "inline_parsing_issue_count":
                len(variables["parsing_issues"]),

            "quality_status_distribution": dict(Counter(

                item["quality_assessment"]["status"]

                for item in inventory
            )),
        },

        "headings": headings,

        "mathematical_evidence": inventory,

        "inline_parsing_issues":
            deepcopy(variables["parsing_issues"]),

        "scientifically_verified": False,
    }


def select_theme_evidence(publications, *, limit=8):

    themes = {}

    for theme, keywords in EDUCATIONAL_THEMES.items():

        selected = []

        for publication in publications:

            candidates = []

            for heading in publication["headings"]:

                matches = match_theme(
                    heading["title_latex"],
                    keywords,
                )

                if matches:

                    candidates.append({
                        "evidence_id": heading["evidence_id"],

                        "evidence_type": "scientific_heading",

                        "publication_identifier":
                            publication["publication_identifier"],

                        "description": heading["title_latex"],

                        "matched_keywords": matches,

                        "score": len(matches),
                    })

            for equation in publication["mathematical_evidence"]:

                if (
                    equation["quality_assessment"]["status"]
                    == "quarantined"
                ):
                    continue

                text = " ".join((

                    equation["scientific_section"] or "",

                    equation["latex"],

                    equation["preceding_context"],

                    equation["following_context"],
                ))

                matches = match_theme(text, keywords)

                if matches:

                    candidates.append({

                        "evidence_id": equation["evidence_id"],

                        "evidence_type": "mathematical_expression",

                        "publication_identifier":
                            publication["publication_identifier"],

                        "description":
                            equation["scientific_section"],

                        "matched_keywords": matches,

                        "score": len(matches),
                    })

            candidates.sort(
                key=lambda item: (
                    -item["score"],
                    item["evidence_id"],
                )
            )

            selected.extend(candidates[:limit])

        themes[theme] = {

            "matched_evidence_count": len(selected),

            "publication_count": len({
                item["publication_identifier"]
                for item in selected
            }),

            "selected_evidence": selected,

            "scientific_relevance_verified": False,

            "review_required": True,
        }

    return themes


def build_multipublication_evidence(publications):

    identities = [
        item["publication_identifier"]
        for item in publications
    ]

    require(
        len(identities) == len(set(identities)),
        "Duplicate publication identity.",
    )

    mathematics = [

        item

        for publication in publications

        for item in publication["mathematical_evidence"]
    ]

    themes = select_theme_evidence(publications)

    return {

        "multipublication_evidence_version":
            EVIDENCE_VERSION,

        "topic_key": "black_hole_parameter_inference",

        "summary": {
            "publication_count": len(publications),

            "display_expression_count": len(mathematics),

            "quarantined_expression_count": sum(

                item["quality_assessment"]["status"]
                == "quarantined"

                for item in mathematics
            ),

            "educational_theme_count": len(themes),

            "inline_expression_count": sum(

                item["summary"]["inline_expression_count"]

                for item in publications
            ),

            "definition_candidate_count": sum(

                item["summary"]["definition_candidate_count"]

                for item in publications
            ),

            "scientifically_verified_expressions": 0,
        },

        "publications": deepcopy(publications),

        "educational_themes": themes,

        "scientific_policy": {

            "quarantined_evidence_excluded_from_selection": True,

            "keyword_matching_is_heuristic": True,

            "original_source_preserved": True,

            "automatic_scientific_approval": False,
        },

        "scientifically_verified": False,

        "review_required": True,

        "network_requests_performed": 0,

        "ai_requests_performed": 0,
    }
