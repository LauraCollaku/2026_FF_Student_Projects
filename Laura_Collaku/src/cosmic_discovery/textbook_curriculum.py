"""Explicit scientific curriculum integration."""

import json

from copy import deepcopy
from pathlib import Path

from .textbook_retrieval import (
    load_lessons,
    enrich_references,
    retrieve_lessons,
)

ROOT = Path("data/scientific_library")

LIBRARY = ROOT / "textbook_lessons_v2.json"

MAPPING = ROOT / "textbook_topic_mapping_v2.json"


def retrieve_curriculum_lessons(question, *, limit=5):

    return enrich_references(
        retrieve_lessons(
            question,
            limit=limit,
            library_path=LIBRARY
        )
    )


def integrate_curriculum(book):

    result = deepcopy(book)

    lessons = {
        lesson["lesson_id"]: lesson
        for lesson in enrich_references(
            load_lessons(LIBRARY)
        )
    }

    mapping = json.loads(
        MAPPING.read_text(encoding="utf-8")
    )["mapping"]

    excluded = {
        item["topic_key"]
        for item in result.get("excluded_topics", [])
    }

    conflicting = {
        item["topic_key"]
        for item in result.get("conflicting_topics", [])
    }

    used = set()
    linked_topics = 0

    for key, topic in result["topics"].items():

        # Remove previous heuristic associations
        # only from this newly constructed copy.

        topic.pop(
            "textbook_lesson_associations",
            None
        )

        if key in excluded or key in conflicting:
            continue

        ids = mapping.get(key, [])

        if not ids:
            continue

        topic["textbook_lesson_associations"] = [
            {
                "lesson_id": lesson_id,
                "association_status":
                    "editorially_selected_candidate",
                "scientific_applicability_verified": False
            }
            for lesson_id in ids
        ]

        linked_topics += 1
        used.update(ids)

    result["textbook_knowledge"] = {
        "integration_version": "2.0.0",
        "lessons": {
            key: lessons[key]
            for key in sorted(used)
        },
        "summary": {
            "available_library_lessons": len(lessons),
            "associated_lessons": len(used),
            "associated_topics": linked_topics,
            "scientifically_verified": False,
            "editorial_review_required": True
        }
    }

    return result
