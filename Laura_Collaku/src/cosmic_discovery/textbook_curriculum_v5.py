"""Version four scientific curriculum."""

import json
from pathlib import Path
from copy import deepcopy

from .textbook_retrieval import retrieve_lessons, load_lessons

ROOT = Path("data/scientific_library")
LIBRARY = ROOT / "textbook_lessons_v4.json"
MAPPING = ROOT / "textbook_topic_mapping_v5.json"


def enrich_references(lessons):

    sources = {}

    for filename in (
        "textbook_registry.json",
        "external_scientific_sources_v1.json"
    ):
        data = json.loads(
            (ROOT / filename).read_text(encoding="utf-8")
        )

        for source in data["sources"]:
            sources[source["source_id"]] = source

    output = deepcopy(lessons)

    for lesson in output:
        for reference in lesson["references"]:
            source = sources[reference["source_id"]]

            reference["title"] = source["title"]
            reference["authors"] = source["authors"]

            if source.get("url"):
                reference["url"] = source["url"]

            reference["source_passage_verified"] = False

    return output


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
        for lesson in enrich_references(load_lessons(LIBRARY))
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
    linked = 0

    for key, topic in result["topics"].items():

        topic.pop("textbook_lesson_associations", None)

        if key in excluded or key in conflicting:
            continue

        lesson_ids = mapping.get(key, [])

        if not lesson_ids:
            continue

        topic["textbook_lesson_associations"] = [
            {
                "lesson_id": lesson_id,
                "association_status":
                    "editorially_selected_candidate",
                "scientific_applicability_verified": False
            }
            for lesson_id in lesson_ids
        ]

        used.update(lesson_ids)
        linked += 1

    result["textbook_knowledge"] = {
        "integration_version": "5.0.0",
        "lessons": {
            key: lessons[key]
            for key in sorted(used)
        },
        "summary": {
            "available_library_lessons": len(lessons),
            "associated_lessons": len(used),
            "associated_topics": linked,
            "scientifically_verified": False,
            "editorial_review_required": True
        }
    }

    return result
