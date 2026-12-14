"""Conservative static mathematical macro substitution."""

import re

from copy import deepcopy
from collections import defaultdict

from .document_latex import (
    LatexParsingError,
    read_group,
)

from .document_latex_context import (
    COMMAND_PATTERN,
    skip_whitespace,
)


EXPANSION_VERSION = "1.0.0"

MAX_EXPANSIONS = 1000
MAX_OUTPUT_CHARACTERS = 100000


def read_optional_argument(text, start):

    if text[start:start + 1] != "[":

        raise LatexParsingError(
            "Expected optional argument."
        )

    depth = 0
    position = start + 1

    while position < len(text):

        character = text[position]

        if character == "\\":
            position += 2
            continue

        if character == "{":
            depth += 1

        elif character == "}":
            depth -= 1

            if depth < 0:
                raise LatexParsingError(
                    "Unbalanced optional argument."
                )

        elif character == "]" and depth == 0:

            return (
                text[start + 1:position],
                position + 1,
            )

        position += 1

    raise LatexParsingError(
        "Unclosed optional argument."
    )


def substitute_macro(text, position, definition):

    count = definition["argument_count"]
    default = definition["optional_default"]
    body = definition["definition_body"]

    if (
        definition["definition_status"]
            != "source_definition_candidate"
        or definition["declaration_type"] != "newcommand"
        or type(count) is not int
        or not 0 <= count <= 9
        or not isinstance(body, str)
    ):

        raise LatexParsingError(
            "Unsupported macro definition."
        )

    if default is not None and count == 0:

        raise LatexParsingError(
            "Invalid optional argument declaration."
        )

    arguments = []

    if default is not None:

        position = skip_whitespace(text, position)

        if text[position:position + 1] == "[":

            argument, position = read_optional_argument(
                text,
                position,
            )

        else:

            argument = default

        arguments.append(argument)

    while len(arguments) < count:

        position = skip_whitespace(text, position)

        argument, position = read_group(
            text,
            position,
        )

        arguments.append(argument)

    if re.search(r"#(?![1-9])", body):

        raise LatexParsingError(
            "Unsupported macro parameter syntax."
        )

    def replace(match):

        number = int(match.group(1))

        if not 1 <= number <= len(arguments):

            raise LatexParsingError(
                "Invalid macro parameter reference."
            )

        return arguments[number - 1]

    expanded = re.sub(
        r"#([1-9])",
        replace,
        body,
    )

    return expanded, position, arguments


def expand_expression(
    latex,
    definitions,
    *,
    approved_macros,
):

    index = defaultdict(list)

    for definition in definitions:

        index[definition["macro_name"]].append(
            definition
        )

    output = []
    events = []
    issues = []

    position = 0

    while position < len(latex):

        match = COMMAND_PATTERN.search(
            latex,
            position,
        )

        if match is None:

            output.append(latex[position:])
            break

        output.append(
            latex[position:match.start()]
        )

        name = match.group()

        if name not in approved_macros:

            output.append(name)
            position = match.end()
            continue

        candidates = index.get(name, [])

        if len(candidates) != 1:

            issues.append({
                "macro_name": name,
                "reason": "missing_or_ambiguous_definition",
            })

            output.append(name)
            position = match.end()
            continue

        definition = candidates[0]

        try:

            expanded, end, arguments = substitute_macro(
                latex,
                match.end(),
                definition,
            )

        except LatexParsingError as error:

            issues.append({
                "macro_name": name,
                "reason": str(error),
            })

            output.append(name)
            position = match.end()
            continue

        if len(events) >= MAX_EXPANSIONS:

            raise LatexParsingError(
                "Macro substitution limit exceeded."
            )

        output.append(expanded)

        events.append({

            "macro_name": name,

            "original_invocation":
                latex[match.start():end],

            "expanded_latex": expanded,

            "arguments": arguments,

            "definition_source_file":
                definition["source_file"],

            "definition_source_line":
                definition["start_line"],

            "active_definition_verified": False,
        })

        position = end

    result = "".join(output)

    if len(result) > MAX_OUTPUT_CHARACTERS:

        raise LatexParsingError(
            "Expanded expression exceeds size limit."
        )

    remaining = sorted(

        set(COMMAND_PATTERN.findall(result))
        & set(index)

    )

    return {

        "original_latex": latex,

        "expanded_latex": result,

        "expansion_events": events,

        "remaining_custom_macros": remaining,

        "expansion_issues": issues,

        "expansion_status": (

            "partial_or_unresolved_expansion"

            if remaining or issues

            else "static_substitution_available"

            if events

            else "no_detected_custom_macro_substitution"
        ),

        "scientifically_verified": False,
        "review_required": True,
    }


def expand_scientific_context(
    context,
    *,
    approved_macros,
):

    approved = set(approved_macros)

    definitions = context["macro_definitions"]

    packages = []

    for expression in context["expression_packages"]:

        expansion = expand_expression(
            expression["latex"],
            definitions,
            approved_macros=approved,
        )

        packages.append({

            **deepcopy(expression),

            "static_macro_expansion": expansion,
        })

    return {

        "expansion_version": EXPANSION_VERSION,

        "source": deepcopy(context["source"]),

        "approved_macros": sorted(approved),

        "summary": {

            "expression_package_count": len(packages),

            "expressions_with_substitutions": sum(
                bool(
                    item["static_macro_expansion"][
                        "expansion_events"
                    ]
                )
                for item in packages
            ),

            "total_macro_substitutions": sum(
                len(
                    item["static_macro_expansion"][
                        "expansion_events"
                    ]
                )
                for item in packages
            ),

            "expressions_with_remaining_custom_macros": sum(
                bool(
                    item["static_macro_expansion"][
                        "remaining_custom_macros"
                    ]
                )
                for item in packages
            ),

            "expansion_issue_count": sum(
                len(
                    item["static_macro_expansion"][
                        "expansion_issues"
                    ]
                )
                for item in packages
            ),

            "physical_interpretations_verified": 0,
        },

        "expression_packages": packages,

        "scientific_policy": {

            "original_expressions_preserved": True,

            "static_substitution_only": True,

            "recursive_expansion_performed": False,

            "tex_execution_performed": False,

            "active_macro_definitions_verified": False,
        },

        "scientifically_verified": False,
        "review_required": True,

        "network_requests_performed": 0,
        "ai_requests_performed": 0,
    }
