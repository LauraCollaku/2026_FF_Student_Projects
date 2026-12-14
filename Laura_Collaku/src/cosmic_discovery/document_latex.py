"""Static analysis of original scientific LaTeX sources."""

import bisect
import gzip
import io
import json
import re
import tarfile

from hashlib import sha256
from pathlib import Path
from collections import Counter


LATEX_PARSER_VERSION = "1.0.0"

DEFAULT_CACHE = Path("data/scientific_source_cache")

MAX_ARCHIVE_BYTES = 20 * 1024 * 1024
MAX_DECOMPRESSED_BYTES = 80 * 1024 * 1024
MAX_SOURCE_FILE_BYTES = 5 * 1024 * 1024
MAX_FILES = 2000

DISPLAY_ENVIRONMENTS = {
    "equation",
    "align",
    "alignat",
    "eqnarray",
    "gather",
    "multline",
    "flalign",
    "displaymath",
}


class LatexParsingError(RuntimeError):
    """Invalid or unsupported scientific source."""


def load_latex_sources(identifier, *, cache_root=DEFAULT_CACHE):

    if not re.fullmatch(
        r"\d{4}\.\d{4,5}v[1-9]\d*",
        identifier,
    ):
        raise LatexParsingError(
            "Unsupported versioned arXiv identifier."
        )

    directory = Path(cache_root) / identifier

    manifest = json.loads(
        (directory / "manifest.json").read_text(
            encoding="utf-8"
        )
    )

    with (directory / "source.bin").open("rb") as file:

        content = file.read(MAX_ARCHIVE_BYTES + 1)

    fingerprint = sha256(content).hexdigest()

    if (
        not 0 < len(content) <= MAX_ARCHIVE_BYTES
        or manifest["identifier"] != identifier
        or manifest["byte_count"] != len(content)
        or manifest["sha256"] != fingerprint
    ):

        raise LatexParsingError(
            "Scientific source integrity mismatch."
        )

    if content.startswith(b"\x1f\x8b"):

        with gzip.GzipFile(
            fileobj=io.BytesIO(content)
        ) as compressed:

            decoded = compressed.read(
                MAX_DECOMPRESSED_BYTES + 1
            )

    else:
        decoded = content

    if len(decoded) > MAX_DECOMPRESSED_BYTES:

        raise LatexParsingError(
            "Source archive exceeds decompression limit."
        )

    files = {}

    if manifest["source_format"] == "single_latex_file":

        files["manuscript.tex"] = decoded.decode(
            "utf-8"
        )

    elif manifest["source_format"] == "tar_archive":

        with tarfile.open(
            fileobj=io.BytesIO(decoded),
            mode="r:",
        ) as archive:

            for index, member in enumerate(archive):

                if index >= MAX_FILES:
                    raise LatexParsingError(
                        "Too many archive entries."
                    )

                if not member.isfile():
                    continue

                suffix = Path(member.name).suffix.lower()

                if suffix not in (".tex", ".sty", ".bbl"):
                    continue

                if member.size > MAX_SOURCE_FILE_BYTES:

                    raise LatexParsingError(
                        "Source file exceeds size limit."
                    )

                if member.name in files:

                    raise LatexParsingError(
                        "Duplicate source filename."
                    )

                with archive.extractfile(member) as file:

                    data = file.read()

                try:
                    text = data.decode("utf-8")
                except UnicodeDecodeError:
                    text = data.decode("latin-1")

                files[member.name] = text

    else:

        raise LatexParsingError(
            "Unsupported scientific source format."
        )

    return manifest, files


def mask_nonsemantic_text(text):
    """Mask comments and selected verbatim constructs."""

    pattern = re.compile(
        r"\\begin\{(?:verbatim\*?|lstlisting)\}"
        r".*?\\end\{(?:verbatim\*?|lstlisting)\}"
        r"|\\verb\*?(?P<delimiter>[^a-zA-Z\s])"
        r".*?(?P=delimiter)"
        r"|\\[^\n]"
        r"|%[^\n]*",
        flags=re.DOTALL,
    )

    def replace(match):

        value = match.group()

        if value.startswith((
            "%",
            r"\verb",
            r"\begin{",
        )):

            return "".join(
                "\n" if c == "\n" else " "
                for c in value
            )

        return value

    return pattern.sub(replace, text)


def read_group(text, start, opening="{", closing="}"):
    """Read a balanced LaTeX argument."""

    if start >= len(text) or text[start] != opening:

        raise LatexParsingError(
            "Expected LaTeX argument."
        )

    depth = 1
    index = start + 1

    while index < len(text):

        character = text[index]

        if character == "\\":
            index += 2
            continue

        if character == opening:
            depth += 1

        elif character == closing:

            depth -= 1

            if depth == 0:

                return (
                    text[start + 1:index],
                    index + 1,
                )

        index += 1

    raise LatexParsingError(
        "Unbalanced LaTeX argument."
    )


def extract_headings(text, filename, *, offset=0):

    headings = []

    pattern = re.compile(
        r"\\(section|subsection|subsubsection|"
        r"paragraph|subparagraph)(\*)?\s*"
    )

    for match in pattern.finditer(text):

        position = match.end()

        if text[position:position + 1] == "[":

            _, position = read_group(
                text,
                position,
                "[",
                "]",
            )

        while (
            position < len(text)
            and text[position].isspace()
        ):
            position += 1

        if text[position:position + 1] != "{":
            continue

        title, end = read_group(text, position)

        headings.append({

            "heading_id": len(headings) + 1,

            "heading_level": match.group(1),

            "starred": bool(match.group(2)),

            "title_latex": title.strip(),

            "source_file": filename,

            "start_line": (
                offset + text.count("\n", 0, match.start()) + 1
            ),

            "end_line": (
                offset + text.count("\n", 0, end) + 1
            ),

            "source_offset": match.start(),

            "scientifically_verified": False,
        })

    return headings


def extract_display_math(
    text,
    raw_text,
    filename,
    headings,
    *,
    line_offset=0,
):

    tokens = re.compile(
        r"\\(begin|end)\s*\{([A-Za-z]+\*?)\}"
        r"|\\\[|\\\]"
        r"|\$\$"
        r"|\\(?:[A-Za-z@]+|[^\n])"
    )

    expressions = []
    issues = []

    heading_offsets = [
        item["source_offset"]
        for item in headings
    ]

    active = None

    for token in tokens.finditer(text):

        value = token.group()

        command, environment = token.groups()

        event = None
        kind = None

        if (
            command
            and environment.rstrip("*")
                in DISPLAY_ENVIRONMENTS
        ):

            event = "open" if command == "begin" else "close"
            kind = environment

        elif value == r"\[":

            event = "open"
            kind = "bracket_display"

        elif value == r"\]":

            event = "close"
            kind = "bracket_display"

        elif value == "$$":

            kind = "double_dollar_display"

            event = (
                "close"
                if active and active["kind"] == kind
                else "open"
            )

        if event is None:
            continue

        if event == "open":

            if active is not None:

                issues.append({
                    "reason": "nested_display_math",
                    "source_line": (
                        line_offset
                        + text.count("\n", 0, token.start())
                        + 1
                    ),
                })

                active["nested"].append(kind)

                continue

            active = {
                "kind": kind,
                "start": token.start(),
                "content_start": token.end(),
                "nested": [],
            }

            continue

        if active is None:

            issues.append({
                "reason": "unmatched_math_closing",
                "source_line": (
                    line_offset
                    + text.count("\n", 0, token.start())
                    + 1
                ),
            })

            continue

        if active["nested"]:

            if active["nested"][-1] == kind:
                active["nested"].pop()

            else:
                issues.append({
                    "reason": "mismatched_nested_math",
                    "environment": kind,
                })

            continue

        if active["kind"] != kind:

            issues.append({
                "reason": "mismatched_math_environment",
                "environment": kind,
            })

            continue

        start = active["start"]
        end = token.end()

        latex = text[
            active["content_start"]:token.start()
        ].strip()

        original_latex = raw_text[start:end]

        section_index = bisect.bisect_right(
            heading_offsets,
            start,
        ) - 1

        heading = (
            headings[section_index]
            if section_index >= 0
            else None
        )

        labels = re.findall(
            r"\\label\s*\{([^{}]+)\}",
            latex,
        )

        expressions.append({

            "expression_id": len(expressions) + 1,

            "environment": active["kind"],

            "latex": latex,

            "original_latex": original_latex,

            "labels": labels,

            "source_file": filename,

            "start_line": (
                line_offset
                + text.count("\n", 0, start)
                + 1
            ),

            "end_line": (
                line_offset
                + text.count("\n", 0, end)
                + 1
            ),

            "preceding_heading_id": (
                heading["heading_id"]
                if heading
                else None
            ),

            "preceding_heading": (
                heading["title_latex"]
                if heading
                else None
            ),

            "representation_status":
                "original_source_expression_candidate",

            "macro_expansion_performed": False,

            "physical_interpretation_verified": False,

            "scientifically_verified": False,

            "review_required": True,
        })

        active = None

    if active is not None:

        issues.append({
            "reason": "unclosed_math_environment",
            "environment": active["kind"],
        })

    return expressions, issues


def extract_macro_inventory(files):

    macros = []

    pattern = re.compile(
        r"\\(newcommand|renewcommand|providecommand|"
        r"DeclareMathOperator)\*?\s*"
        r"(?:\{\s*(\\[A-Za-z@]+)\s*\}|"
        r"(\\[A-Za-z@]+))"
        r"|\\(def|gdef|edef|xdef)\s*(\\[A-Za-z@]+)"
    )

    for filename, raw_text in files.items():

        if not filename.endswith((".tex", ".sty")):
            continue

        text = mask_nonsemantic_text(raw_text)

        for match in pattern.finditer(text):

            declaration = match.group(1) or match.group(4)

            name = (
                match.group(2)
                or match.group(3)
                or match.group(5)
            )

            macros.append({

                "macro_name": name,

                "declaration_type": declaration,

                "source_file": filename,

                "source_line": (
                    text.count("\n", 0, match.start()) + 1
                ),

                "expanded": False,

                "review_required": True,
            })

    return macros


def analyze_latex_document(
    identifier,
    *,
    cache_root=DEFAULT_CACHE,
    manuscript=None,
):

    manifest, files = load_latex_sources(
        identifier,
        cache_root=cache_root,
    )

    candidates = manifest["main_document_candidates"]

    if manuscript is None:

        if len(candidates) != 1:

            raise LatexParsingError(
                "Main scientific manuscript is ambiguous."
            )

        manuscript = candidates[0]

    if manuscript not in files:

        raise LatexParsingError(
            "Scientific manuscript not found."
        )

    raw_text = files[manuscript]

    masked = mask_nonsemantic_text(raw_text)

    start = re.search(
        r"\\begin\s*\{document\}",
        masked,
    )

    if start is None:

        raise LatexParsingError(
            "Missing document environment."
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

    body = masked[body_start:body_end]

    raw_body = raw_text[body_start:body_end]

    line_offset = masked.count(
        "\n",
        0,
        body_start,
    )

    headings = extract_headings(
        body,
        manuscript,
        offset=line_offset,
    )

    expressions, issues = extract_display_math(
        body,
        raw_body,
        manuscript,
        headings,
        line_offset=line_offset,
    )

    macros = extract_macro_inventory(files)

    includes = [

        {
            "source_file": manuscript,
            "command": match.group(1),
            "target": match.group(2),
            "resolved": False,
        }

        for match in re.finditer(
            r"\\(input|include)\s*\{([^{}]+)\}",
            masked,
        )
    ]

    return {

        "latex_parser_version": LATEX_PARSER_VERSION,

        "source": {
            "provider": "arxiv",
            "versioned_identifier": identifier,
            "archive_sha256": manifest["sha256"],
            "main_manuscript": manuscript,
        },

        "summary": {
            "heading_count": len(headings),

            "heading_level_distribution": dict(Counter(
                item["heading_level"]
                for item in headings
            )),

            "display_expression_count": len(expressions),

            "labeled_expression_count": sum(
                bool(item["labels"])
                for item in expressions
            ),

            "macro_declaration_count": len(macros),

            "include_directive_count": len(includes),

            "parsing_issue_count": len(issues),

            "physical_interpretations_verified": 0,
        },

        "headings": headings,

        "display_expressions": expressions,

        "macro_inventory": macros,

        "include_directives": includes,

        "parsing_issues": issues,

        "scientific_policy": {
            "original_latex_preserved": True,
            "macro_expansion_performed": False,
            "included_manuscripts_expanded": False,
            "inline_mathematics_extracted": False,
            "source_code_executed": False,
        },

        "scientifically_verified": False,

        "review_required": True,

        "network_requests_performed": 0,

        "ai_requests_performed": 0,
    }
