"""Static extraction of inline mathematics and definition candidates."""

import re

from copy import deepcopy
from collections import Counter

from .document_latex import (
    DEFAULT_CACHE,
    LatexParsingError,
    load_latex_sources,
    mask_nonsemantic_text,
)

from .document_latex_context import get_expression_spans


VARIABLE_ENGINE_VERSION = "1.0.0"

TOKEN_PATTERN = re.compile(
    r"\\\(|\\\)|\\\[|\\\]|\$\$|\$"
    r"|\\(?:[A-Za-z@]+|[^\n])"
)

DEFINITION_PATTERN = re.compile(
    r"\s*(is|are|denotes?|represents?|"
    r"refers to|stands for)\s+",
    flags=re.IGNORECASE,
)

DEFINITION_BOUNDARY = re.compile(
    r"[.,;!?]|\b(?:and|but)\b|\n\s*\n"
    r"|\\(?:section|subsection|begin|end)\b"
)


def line_number(text, position):

    return text.count("\n", 0, position) + 1


def scan_inline_segment(masked, start, end):

    expressions = []
    issues = []

    active = None
    display = None

    for token in TOKEN_PATTERN.finditer(
        masked,
        start,
        end,
    ):

        value = token.group()

        # Ignore display mathematics.

        if display is not None:

            if value == display:
                display = None

            continue

        if active is None:

            if value == "$$":

                display = "$$"
                continue

            if value == r"\[":

                display = r"\]"
                continue

            if value in ("$", r"\("):

                active = {
                    "start": token.start(),
                    "content_start": token.end(),
                    "closing": (
                        "$" if value == "$" else r"\)"
                    ),
                }

            continue

        if value != active["closing"]:
            continue

        latex = masked[
            active["content_start"]:token.start()
        ].strip()

        if latex and len(latex) <= 4000:

            expressions.append({
                "start_offset": active["start"],
                "end_offset": token.end(),
                "latex": latex,
            })

        else:

            issues.append({
                "reason": "empty_or_oversized_inline_expression",
                "source_offset": active["start"],
            })

        active = None

    if active is not None:

        issues.append({
            "reason": "unclosed_inline_math",
            "source_offset": active["start"],
        })

    if display is not None:

        issues.append({
            "reason": "unclosed_display_math",
            "source_offset": start,
        })

    return expressions, issues


def extract_definition_candidate(
    raw,
    masked,
    expression,
    *,
    boundary,
):

    start = expression["end_offset"]

    limit = min(boundary, start + 300)

    following = masked[start:limit]

    match = DEFINITION_PATTERN.match(following)

    if match is None:
        return None

    description_start = start + match.end()

    description = masked[
        description_start:limit
    ]

    stop = DEFINITION_BOUNDARY.search(description)

    description_end = (
        description_start + stop.start()
        if stop
        else limit
    )

    candidate = raw[
        description_start:description_end
    ].strip()

    if not any(c.isalpha() for c in candidate):
        return None

    return {

        "relation": match.group(1).casefold(),

        "definition_text": candidate,

        "source_excerpt": raw[
            expression["start_offset"]:description_end
        ],

        "start_line": line_number(
            raw,
            expression["start_offset"],
        ),

        "end_line": line_number(
            raw,
            description_end,
        ),

        "recognition_method":
            "explicit_definition_phrase_candidate",

        "physical_interpretation_verified": False,

        "review_required": True,
    }


def extract_inline_candidates(
    raw,
    *,
    body_start=0,
    body_end=None,
    excluded_spans=(),
):

    if body_end is None:
        body_end = len(raw)

    masked = mask_nonsemantic_text(raw)

    if len(masked) != len(raw):

        raise LatexParsingError(
            "Source masking changed character offsets."
        )

    intervals = []

    previous = body_start

    for start, end in sorted(excluded_spans):

        if not previous <= start < end <= body_end:

            raise LatexParsingError(
                "Invalid excluded mathematical source span."
            )

        intervals.append((previous, start))

        previous = end

    intervals.append((previous, body_end))

    candidates = []
    issues = []

    for start, end in intervals:

        expressions, segment_issues = scan_inline_segment(
            masked,
            start,
            end,
        )

        issues.extend(segment_issues)

        for index, expression in enumerate(expressions):

            boundary = (
                expressions[index + 1]["start_offset"]
                if index + 1 < len(expressions)
                else end
            )

            definition = extract_definition_candidate(
                raw,
                masked,
                expression,
                boundary=boundary,
            )

            candidates.append({

                **expression,

                "inline_expression_id":
                    len(candidates) + 1,

                "original_latex": raw[
                    expression["start_offset"]:
                    expression["end_offset"]
                ],

                "start_line": line_number(
                    raw,
                    expression["start_offset"],
                ),

                "end_line": line_number(
                    raw,
                    expression["end_offset"],
                ),

                "definition_candidate": definition,

                "scientifically_verified": False,

                "review_required": True,
            })

    return candidates, issues


def build_variable_evidence(
    report,
    *,
    cache_root=DEFAULT_CACHE,
):

    identifier = report["source"][
        "versioned_identifier"
    ]

    manifest, files = load_latex_sources(
        identifier,
        cache_root=cache_root,
    )

    if (
        manifest["sha256"]
        != report["source"]["archive_sha256"]
    ):

        raise LatexParsingError(
            "Scientific source fingerprint mismatch."
        )

    manuscript = report["source"][
        "main_manuscript"
    ]

    raw = files[manuscript]

    masked = mask_nonsemantic_text(raw)

    start = re.search(
        r"\\begin\s*\{document\}",
        masked,
    )

    if start is None:

        raise LatexParsingError(
            "Missing document beginning."
        )

    end = re.search(
        r"\\end\s*\{document\}",
        masked[start.end():],
    )

    if end is None:

        raise LatexParsingError(
            "Missing document ending."
        )

    body_start = start.end()

    body_end = body_start + end.start()

    spans = get_expression_spans(
        report["display_expressions"],
        raw,
    )

    candidates, issues = extract_inline_candidates(
        raw,
        body_start=body_start,
        body_end=body_end,
        excluded_spans=spans,
    )

    for candidate in candidates:

        candidate["source_file"] = manuscript

        preceding = [

            heading

            for heading in report["headings"]

            if heading["start_line"]
                <= candidate["start_line"]

        ]

        candidate["preceding_heading"] = (
            preceding[-1]["title_latex"]
            if preceding
            else None
        )

    definitions = [

        item

        for item in candidates

        if item["definition_candidate"] is not None

    ]

    return {

        "variable_engine_version":
            VARIABLE_ENGINE_VERSION,

        "source": deepcopy(report["source"]),

        "summary": {

            "inline_expression_count":
                len(candidates),

            "definition_candidate_count":
                len(definitions),

            "excluded_display_expression_count":
                len(spans),

            "parsing_issue_count":
                len(issues),

            "definition_relation_distribution":
                dict(Counter(

                    item["definition_candidate"]["relation"]

                    for item in definitions

                )),

            "physical_interpretations_verified": 0,
        },

        "inline_expressions": candidates,

        "variable_definition_candidates": definitions,

        "parsing_issues": issues,

        "scientific_policy": {

            "original_notation_preserved": True,

            "definitions_require_review": True,

            "definition_scope_verified": False,

            "mathematical_equivalence_verified": False,

            "source_code_executed": False,
        },

        "scientifically_verified": False,

        "review_required": True,

        "network_requests_performed": 0,

        "ai_requests_performed": 0,
    }
