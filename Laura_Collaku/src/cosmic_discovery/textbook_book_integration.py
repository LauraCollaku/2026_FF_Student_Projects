"""Integrate reusable textbook lessons into scientific books."""

from copy import deepcopy

from .scientific_chapters import build_scientific_book

from .textbook_retrieval import (
    load_lessons,
    enrich_references,
    tokenize,
)


INTEGRATION_VERSION = "1.0.0"


def match_topic_lessons(topic, lessons):

    topic_text = " ".join([
        topic.get("topic_name", ""),
        topic.get("description", ""),
        " ".join(topic.get("keywords", []))
    ])

    topic_tokens = tokenize(topic_text)

    topic_domains = set(
        topic.get("domains", [])
    )

    matches = []

    for lesson in lessons:

        lesson_tokens = tokenize(
            " ".join(lesson["keywords"])
        )

        matched_keywords = (
            topic_tokens & lesson_tokens
        )

        matched_domains = (
            topic_domains
            & set(lesson["disciplines"])
        )

        if not matched_domains:
            continue

        if len(matched_keywords) < 2:
            continue

        score = (
            3 * len(matched_keywords)
            + 2 * len(matched_domains)
        )

        matches.append({
            "lesson_id": lesson["lesson_id"],
            "score": score,
            "matched_keywords": sorted(
                matched_keywords
            ),
            "matched_domains": sorted(
                matched_domains
            ),
            "association_status":
                "candidate_relevance",
            "scientific_applicability_verified": False
        })

    return sorted(
        matches,
        key=lambda item: (
            -item["score"],
            item["lesson_id"]
        )
    )


def integrate_textbook_knowledge(book):

    result = deepcopy(book)

    lessons = enrich_references(
        load_lessons()
    )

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

    for topic_key, topic in result["topics"].items():

        if topic_key in excluded or topic_key in conflicting:
            continue

        matches = match_topic_lessons(
            topic,
            lessons
        )

        if not matches:
            continue

        topic["textbook_lesson_associations"] = matches

        linked_topics += 1

        used.update(
            item["lesson_id"]
            for item in matches
        )

    result["textbook_knowledge"] = {
        "integration_version": INTEGRATION_VERSION,

        "lessons": {
            lesson["lesson_id"]: lesson
            for lesson in lessons
            if lesson["lesson_id"] in used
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


def build_textbook_enriched_book(
    object_id,
    database_path=None
):

    book = build_scientific_book(
        object_id,
        database_path=database_path
    )

    return integrate_textbook_knowledge(book)
