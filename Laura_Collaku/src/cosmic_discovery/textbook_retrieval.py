"""Retrieve original textbook-informed scientific lessons."""

import json
import re

from pathlib import Path

from .ai_tutor import (
    TUTOR_INSTRUCTIONS,
    MAX_QUESTION_CHARACTERS,
)

from .scientific_context import build_scientific_context
from .ai_openai import prepare_openai_request


LIBRARY_PATH = Path(
    "data/scientific_library/textbook_lessons_v1.json"
)

REGISTRY_PATH = Path(
    "data/scientific_library/textbook_registry.json"
)


def tokenize(text):
    return set(
        re.findall(r"[a-z0-9]+", text.casefold())
    )


def load_lessons(library_path=LIBRARY_PATH):

    data = json.loads(
        Path(library_path).read_text(encoding="utf-8")
    )

    lessons = data["lessons"]

    identifiers = [
        item["lesson_id"] for item in lessons
    ]

    if len(identifiers) != len(set(identifiers)):
        raise ValueError("Duplicate lesson identifiers.")

    return lessons


def retrieve_lessons(
    question,
    *,
    disciplines=(),
    limit=5,
    library_path=LIBRARY_PATH,
):

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be nonempty.")

    if type(limit) is not int or not 1 <= limit <= 12:
        raise ValueError("Invalid retrieval limit.")

    query = tokenize(question)

    disciplines = set(disciplines)

    matches = []

    for lesson in load_lessons(library_path):

        keyword_tokens = tokenize(
            " ".join(lesson["keywords"])
        )

        title_tokens = tokenize(lesson["title"])

        keyword_overlap = query & keyword_tokens

        title_overlap = query & title_tokens

        discipline_overlap = (
            disciplines & set(lesson["disciplines"])
        )

        score = (
            3 * len(keyword_overlap)
            + 2 * len(title_overlap)
            + len(discipline_overlap)
        )

        if score == 0:
            continue

        matches.append({
            **lesson,
            "retrieval_score": score,
            "matched_keywords": sorted(keyword_overlap),
            "matched_disciplines": sorted(
                discipline_overlap
            )
        })

    matches.sort(
        key=lambda item: (
            -item["retrieval_score"],
            item["lesson_id"]
        )
    )

    return matches[:limit]


def enrich_references(lessons):

    registry = json.loads(
        REGISTRY_PATH.read_text(encoding="utf-8")
    )

    sources = {
        item["source_id"]: item
        for item in registry["sources"]
    }

    output = []

    for lesson in lessons:

        references = []

        for reference in lesson["references"]:

            source = sources[reference["source_id"]]

            references.append({
                **reference,
                "title": source["title"],
                "authors": source["authors"],
                "redistribution_authorized": False,
                "source_passage_verified": False
            })

        output.append({
            **lesson,
            "references": references
        })

    return output


def prepare_textbook_tutor_request(
    canonical_name,
    question,
    *,
    model,
    database_path=None,
    educational_level="intermediate",
    max_output_tokens=2048,
):

    if educational_level not in {
        "beginner", "intermediate", "advanced"
    }:
        raise ValueError("Unknown educational level.")

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Invalid question.")

    question = question.strip()

    if len(question) > MAX_QUESTION_CHARACTERS:
        raise ValueError("Question is too long.")

    context = build_scientific_context(
        canonical_name,
        database_path=database_path
    )

    retrieved = enrich_references(
        retrieve_lessons(question, limit=4)
    )

    payload = {
        "question": question,
        "educational_level": educational_level,
        "scientific_context": context,
        "retrieved_educational_knowledge": retrieved,
        "retrieval_method": "deterministic_keyword_search",
        "retrieved_content_is_editorial_draft": True
    }

    instructions = TUTOR_INSTRUCTIONS + """

ADDITIONAL EDUCATIONAL REQUIREMENTS:

Adapt the explanation to the requested difficulty.

Use retrieved lessons when relevant.

Treat retrieved lessons as original educational drafts,
not independently verified textbook extracts.

Do not claim to have inspected textbook passages
that are not supplied.

Clearly separate general physical theory from
observed properties of the current object.

Explain equations, notation and assumptions.

Do not invent discovery dates or discoverers.

Do not infer object-specific measurements
from general theoretical material.

If retrieved material is insufficient, acknowledge it.

When useful, include a worked example and a question
that encourages independent scientific reasoning.
"""

    return prepare_openai_request(
        model=model,
        instructions=instructions,
        input_text=json.dumps(
            payload,
            ensure_ascii=False,
            allow_nan=False,
            sort_keys=True
        ),
        max_output_tokens=max_output_tokens
    )
