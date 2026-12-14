"""Source-grounded educational lesson draft generation."""

import re
from copy import deepcopy


SYNTHESIS_VERSION = "1.0.0"


class EducationalSynthesisError(RuntimeError):
    """Invalid educational synthesis input."""


def require(condition, message):

    if not condition:
        raise EducationalSynthesisError(message)


def build_educational_draft(evidence, plan):

    identifier = evidence["publication_identifier"]

    require(
        identifier == plan["publication_identifier"],
        "Publication identity mismatch.",
    )

    provenance = evidence["source_provenance"]

    require(
        provenance["latex"]["archive_sha256"]
        == plan["archive_sha256"],
        "Scientific source fingerprint mismatch.",
    )

    packages = evidence["mathematical_evidence_packages"]

    index = {
        item["expression_id"]: item
        for item in packages
    }

    require(
        len(index) == len(packages),
        "Duplicate evidence identifiers.",
    )

    sections = []
    used_evidence = {}

    for section in plan["sections"]:

        selected = []

        for identity in section.get("evidence_ids", []):

            require(
                identity in index,
                f"Unknown mathematical evidence: {identity}",
            )

            item = index[identity]

            expansion = item["static_macro_expansion"]

            require(
                not expansion["expansion_issues"],
                "Unresolved mathematical expansion issue.",
            )

            require(
                not expansion["remaining_custom_macros"],
                "Unsupported mathematical macro.",
            )

            selected.append(identity)

            if identity in used_evidence:
                continue

            used_evidence[identity] = {

                "expression_id": identity,

                "publication_identifier": identifier,

                "source_file": item["source_file"],

                "start_line": item["start_line"],

                "end_line": item["end_line"],

                "scientific_section": item["section"],

                "labels": deepcopy(item["labels"]),

                "original_latex": item["original_latex"],

                "expanded_latex":
                    expansion["expanded_latex"],

                "definition_candidates": [],

                "scientifically_verified": False,

                "review_required": True,
            }

        sections.append({

            "title": section["title"],

            "educational_level":
                section["educational_level"],

            "explanation": section["explanation"],

            "evidence_ids": selected,

            "content_origin":
                "curated_educational_template",

            "scientifically_verified": False,
        })

    # Select specific definition candidates without approving them.

    for selection in plan.get("definition_selections", []):

        identity = selection["expression_id"]

        require(
            identity in used_evidence,
            "Definition belongs to unused evidence.",
        )

        matches = [

            item

            for item in index[identity][
                "linked_definition_candidates"
            ]

            if item["notation"] == selection["notation"]

            and item["source_line"] == selection["source_line"]

        ]

        require(
            len(matches) == 1,
            "Missing or ambiguous definition candidate.",
        )

        definition = deepcopy(matches[0])

        definition["definition_approved"] = False

        used_evidence[identity][
            "definition_candidates"
        ].append(definition)

    return {

        "synthesis_version": SYNTHESIS_VERSION,

        "topic_key": plan["topic_key"],

        "lesson_title": plan["lesson_title"],

        "scientific_scope": "general_theory",

        "publication_identifier": identifier,

        "source_provenance": deepcopy(provenance),

        "learning_objectives":
            deepcopy(plan["learning_objectives"]),

        "sections": sections,

        "mathematical_evidence":
            list(used_evidence.values()),

        "exercises": deepcopy(plan["exercises"]),

        "limitations": deepcopy(plan["limitations"]),

        "references": [

            {
                "reference_id": identifier,

                "url": f"https://arxiv.org/abs/{identifier}",

                "source_role":
                    "scientific_method_and_mathematical_evidence",
            }

        ],

        "summary": {

            "educational_section_count": len(sections),

            "mathematical_evidence_count": len(used_evidence),

            "exercise_count": len(plan["exercises"]),

            "selected_definition_candidate_count": sum(
                len(item["definition_candidates"])
                for item in used_evidence.values()
            ),
        },

        "editorial_status": "draft",

        "educational_content_approved": False,

        "scientifically_verified": False,

        "review_required": True,

        "ai_requests_performed": 0,

        "network_requests_performed": 0,
    }


def render_educational_markdown(draft):

    lines = [

        "# " + draft["lesson_title"],

        "",

        "**Editorial status: Scientific draft requiring review.**",

        "",

        "## Learning objectives",

        "",
    ]

    for objective in draft["learning_objectives"]:
        lines.append("- " + objective)

    evidence = {

        item["expression_id"]: item

        for item in draft["mathematical_evidence"]
    }

    for section in draft["sections"]:

        lines.extend([

            "",

            "## " + section["title"],

            "",

            "*" + section["educational_level"] + "*",

            "",

            section["explanation"],

        ])

        for identity in section["evidence_ids"]:

            item = evidence[identity]

            # Remove equation labels for display only.
            # Original source remains untouched in the JSON.

            latex = re.sub(
                r"\\label\s*\{[^{}]+\}",
                "",
                item["expanded_latex"],
            ).strip()

            lines.extend([

                "",

                "$$",

                latex,

                "$$",

                "",

                f"Source: arXiv:{item['publication_identifier']}, "
                f"{item['source_file']}, "
                f"lines {item['start_line']}-{item['end_line']}.",
            ])

            if item["definition_candidates"]:

                lines.extend([
                    "",
                    "**Source-derived definition candidates:**",
                    "",
                ])

                for definition in item["definition_candidates"]:

                    meaning = definition[
                        "definition_candidate"
                    ]["definition_text"]

                    lines.append(

                        f"- ${definition['notation']}$: "
                        f"{meaning} "
                        f"(source line {definition['source_line']}; "
                        "review required)."
                    )

    lines.extend(["", "## Exercises", ""])

    for number, exercise in enumerate(
        draft["exercises"],
        start=1,
    ):

        lines.extend([

            f"### Exercise {number}",

            "",

            exercise["question"],

            "",

            "**Suggested solution:**",

            "",

            exercise["solution"],

            "",
        ])

    lines.extend(["", "## Scientific limitations", ""])

    for limitation in draft["limitations"]:
        lines.append("- " + limitation)

    lines.extend(["", "## References", ""])

    for reference in draft["references"]:

        lines.append(

            f"- [{reference['reference_id']}]"
            f"({reference['url']})"
        )

    return "\n".join(lines) + "\n"
