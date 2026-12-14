"""Source-grounded context for scientific LaTeX expressions."""

import re

from collections import defaultdict
from copy import deepcopy

from .document_latex import (
    DEFAULT_CACHE,
    LatexParsingError,
    load_latex_sources,
    mask_nonsemantic_text,
    read_group,
)


CONTEXT_VERSION = "1.0.0"


MACRO_PATTERN = re.compile(
    r"\\(newcommand|renewcommand|providecommand|"
    r"DeclareMathOperator)\*?\s*"
    r"(?:\{\s*(\\[A-Za-z@]+)\s*\}|"
    r"(\\[A-Za-z@]+))"
    r"|\\(def|gdef|edef|xdef)\s*(\\[A-Za-z@]+)"
)


COMMAND_PATTERN = re.compile(
    r"\\(?:[A-Za-z@]+|[^\n])"
)


def skip_whitespace(text, position):

    while (
        position < len(text)
        and text[position].isspace()
    ):
        position += 1

    return position


def collect_macro_definitions(files):

    definitions = []

    for filename, raw in files.items():

        if not filename.endswith((".tex", ".sty")):
            continue

        text = mask_nonsemantic_text(raw)

        for match in MACRO_PATTERN.finditer(text):

            declaration = match.group(1) or match.group(4)

            name = (
                match.group(2)
                or match.group(3)
                or match.group(5)
            )

            position = skip_whitespace(
                text,
                match.end(),
            )

            record = {
                "macro_name": name,
                "declaration_type": declaration,
                "source_file": filename,

                "start_line": (
                    text.count("\n", 0, match.start()) + 1
                ),

                "argument_count": None,
                "optional_default": None,
                "definition_body": None,
                "original_declaration": None,
                "definition_status": "unresolved",
                "active_definition_verified": False,
                "review_required": True,
            }

            try:

                if match.group(1):

                    argument_count = 0

                    if text[position:position + 1] == "[":

                        count, position = read_group(
                            text,
                            position,
                            "[",
                            "]",
                        )

                        argument_count = int(count.strip())

                        if not 0 <= argument_count <= 9:
                            raise ValueError(
                                "Invalid macro argument count."
                            )

                        position = skip_whitespace(
                            text,
                            position,
                        )

                        if text[position:position + 1] == "[":

                            default, position = read_group(
                                text,
                                position,
                                "[",
                                "]",
                            )

                            record["optional_default"] = default

                    record["argument_count"] = argument_count

                else:

                    brace = text.find("{", position)

                    if brace < 0 or brace - position > 256:

                        raise LatexParsingError(
                            "Unsupported macro parameter syntax."
                        )

                    parameters = text[
                        position:brace
                    ].strip()

                    record["parameter_text"] = parameters

                    if not re.fullmatch(
                        r"(?:#[1-9])*",
                        parameters,
                    ):

                        raise LatexParsingError(
                            "Delimited macro parameters require review."
                        )

                    record["argument_count"] = len(
                        re.findall(r"#[1-9]", parameters)
                    )

                    position = brace

                position = skip_whitespace(
                    text,
                    position,
                )

                body, end = read_group(
                    text,
                    position,
                )

                record.update({
                    "definition_body": body,

                    "original_declaration":
                        raw[match.start():end],

                    "end_line":
                        text.count("\n", 0, end) + 1,

                    "definition_status":
                        "source_definition_candidate",
                })

            except (LatexParsingError, ValueError) as error:

                record["parsing_note"] = str(error)

            definitions.append(record)

    return definitions


def get_expression_spans(expressions, raw):

    line_starts = [0]

    line_starts.extend(
        match.end()
        for match in re.finditer("\n", raw)
    )

    spans = []

    for expression in expressions:

        line = expression["start_line"]

        if not 1 <= line <= len(line_starts):

            raise LatexParsingError(
                "Invalid expression source line."
            )

        original = expression["original_latex"]

        start = raw.find(
            original,
            line_starts[line - 1],
        )

        if start < 0:

            raise LatexParsingError(
                "Original expression not found."
            )

        end = start + len(original)

        if (
            raw.count("\n", 0, start) + 1 != line
            or raw.count("\n", 0, end) + 1
                != expression["end_line"]
        ):

            raise LatexParsingError(
                "Expression source location mismatch."
            )

        if spans and start < spans[-1][1]:

            raise LatexParsingError(
                "Overlapping mathematical source spans."
            )

        spans.append((start, end))

    return spans


def build_latex_scientific_context(
    report,
    *,
    cache_root=DEFAULT_CACHE,
    context_characters=1500,
):

    if (
        type(context_characters) is not int
        or not 1 <= context_characters <= 10000
    ):

        raise ValueError(
            "Invalid source context length."
        )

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

    manuscript = report["source"]["main_manuscript"]

    raw = files[manuscript]

    definitions = collect_macro_definitions(files)

    macro_index = defaultdict(list)

    for definition in definitions:

        macro_index[
            definition["macro_name"]
        ].append(definition)

    expressions = report["display_expressions"]

    if any(
        item["source_file"] != manuscript
        for item in expressions
    ):

        raise LatexParsingError(
            "Multiple manuscript files require separate analysis."
        )

    spans = get_expression_spans(
        expressions,
        raw,
    )

    packages = []

    for index, expression in enumerate(expressions):

        start, end = spans[index]

        previous_end = (
            spans[index - 1][1]
            if index > 0
            else 0
        )

        next_start = (
            spans[index + 1][0]
            if index + 1 < len(spans)
            else len(raw)
        )

        before_start = max(
            previous_end,
            start - context_characters,
        )

        after_end = min(
            next_start,
            end + context_characters,
        )

        commands = sorted(set(
            COMMAND_PATTERN.findall(
                expression["latex"]
            )
        ))

        linked_macros = [
            {
                "macro_name": command,

                "definition_candidates":
                    deepcopy(macro_index[command]),

                "definition_ambiguous":
                    len(macro_index[command]) > 1,

                "expanded": False,
            }

            for command in commands

            if command in macro_index
        ]

        packages.append({

            "expression_id":
                expression["expression_id"],

            "source_file": manuscript,

            "start_line": expression["start_line"],
            "end_line": expression["end_line"],

            "section": expression["preceding_heading"],

            "labels": deepcopy(expression["labels"]),

            "original_latex": expression["original_latex"],

            "latex": expression["latex"],

            "preceding_source_context":
                raw[before_start:start],

            "following_source_context":
                raw[end:after_end],

            "preceding_context_start_line":
                raw.count("\n", 0, before_start) + 1,

            "following_context_end_line":
                raw.count("\n", 0, after_end) + 1,

            "latex_commands": commands,

            "custom_macro_dependencies": linked_macros,

            "macro_expansion_performed": False,

            "physical_interpretation_verified": False,

            "scientifically_verified": False,

            "review_required": True,
        })

    return {

        "latex_context_version": CONTEXT_VERSION,

        "source": deepcopy(report["source"]),

        "summary": {

            "expression_package_count": len(packages),

            "macro_declaration_count": len(definitions),

            "macro_definition_candidate_count": sum(
                item["definition_status"]
                == "source_definition_candidate"
                for item in definitions
            ),

            "unresolved_macro_definition_count": sum(
                item["definition_status"] == "unresolved"
                for item in definitions
            ),

            "expressions_with_custom_macros": sum(
                bool(item["custom_macro_dependencies"])
                for item in packages
            ),

            "physical_interpretations_verified": 0,
        },

        "macro_definitions": definitions,

        "expression_packages": packages,

        "scientific_policy": {

            "original_source_preserved": True,
            "source_context_is_not_verified_interpretation": True,
            "macro_expansion_performed": False,
            "source_code_executed": False,
        },

        "scientifically_verified": False,
        "review_required": True,

        "network_requests_performed": 0,
        "ai_requests_performed": 0,
    }
