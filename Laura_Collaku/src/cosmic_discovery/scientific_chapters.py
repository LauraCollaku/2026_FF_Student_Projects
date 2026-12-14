"""Structured scientific chapters for Cosmic Discovery."""

from .research_catalogue import (
    RESEARCH_DOMAINS,
    RESEARCH_CATALOGUE_VERSION,
    get_research_topic_definition,
)

from .research_resolution import (
    resolve_entity_research_topics,
)

from .scientific_context import (
    build_scientific_context,
    normalize_context_value,
)


from .scientific_relationship_topics import (
    build_relationship_topic_index,
    RELATIONSHIP_TOPIC_VERSION,
)

from .scientific_knowledge_library import (
    get_scientific_knowledge,
    KNOWLEDGE_LIBRARY_VERSION,
)

CHAPTER_ENGINE_VERSION = "1.2.0"


class ScientificChapterError(RuntimeError):
    """Scientific chapters could not be constructed."""


def build_chapter_index(resolution):
    """Organize resolved research topics into disciplines."""

    plan = resolution["research_plan"]

    if plan is None:
        return [], {}

    topics = {}
    domains = {}

    excluded = {
        item["topic_key"]
        for item in plan["excluded_topics"]
    }

    conflicting = {
        item["topic_key"]
        for item in plan["conflicting_topics"]
    }

    for item in plan["included_topics"]:

        topic_key = item["topic_key"]

        if topic_key in excluded or topic_key in conflicting:
            raise ScientificChapterError(
                f"Inconsistent research resolution: {topic_key}"
            )

        if topic_key in topics:
            raise ScientificChapterError(
                f"Duplicate scientific topic: {topic_key}"
            )

        definition = get_research_topic_definition(
            topic_key
        )

        topics[topic_key] = {
            **definition,

            "research_resolution": item,

            "general_theory": {
                "status": "pending",
                "content": [],
            },

            "object_specific_knowledge": {
                "status": "pending",
                "content": [],
            },

            "mathematical_content": {
                "status": "pending",
                "equations": [],
                "derivations": [],
            },

            "scientific_visualizations": [],

            "scientific_references": [],

            "open_research_questions": [],

            "educational_exercises": [],
        }

        for domain_key in definition["domains"]:

            name, description = RESEARCH_DOMAINS[
                domain_key
            ]

            if domain_key not in domains:

                domains[domain_key] = {
                    "domain_key": domain_key,
                    "title": name,
                    "description": description,
                    "topic_keys": [],
                }

            domains[domain_key]["topic_keys"].append(
                topic_key
            )

    chapters = []

    for domain_key in sorted(domains):

        chapter = domains[domain_key]

        chapter["topic_keys"].sort()

        chapter["topic_count"] = len(
            chapter["topic_keys"]
        )

        chapters.append(chapter)

    return chapters, dict(sorted(topics.items()))



def integrate_relationship_topics(book):
    """Expand a scientific book with relational knowledge."""

    related = build_relationship_topic_index(book)

    original_keys = set(book["topics"])

    for key, relationship_topic in related.items():

        if key not in book["topics"]:

            definition = get_research_topic_definition(key)

            book["topics"][key] = {
                **definition,

                "research_resolution": None,

                "general_theory": {
                    "status": "pending",
                    "content": [],
                },

                "object_specific_knowledge": {
                    "status": "pending",
                    "content": [],
                },

                "mathematical_content": {
                    "status": "pending",
                    "equations": [],
                    "derivations": [],
                },

                "scientific_visualizations": [],
                "scientific_references": [],
                "open_research_questions": [],
                "educational_exercises": [],
            }

        book["topics"][key]["relationship_context"] = (
            relationship_topic
        )

    domains = {}

    for key, topic in sorted(book["topics"].items()):

        for domain_key in topic["domains"]:

            name, description = RESEARCH_DOMAINS[domain_key]

            if domain_key not in domains:

                domains[domain_key] = {
                    "domain_key": domain_key,
                    "title": name,
                    "description": description,
                    "topic_keys": [],
                }

            domains[domain_key]["topic_keys"].append(key)

    book["chapters"] = []

    for domain_key in sorted(domains):

        chapter = domains[domain_key]

        chapter["topic_count"] = len(
            chapter["topic_keys"]
        )

        book["chapters"].append(chapter)

    book["topics"] = dict(sorted(book["topics"].items()))

    book["relationship_topic_version"] = (
        RELATIONSHIP_TOPIC_VERSION
    )

    book["coverage"].update({
        "domain_count": len(book["chapters"]),
        "topic_count": len(book["topics"]),
        "classification_topic_count": len(original_keys),
        "relationship_topic_count": len(related),
        "additional_relationship_topics": len(
            set(related) - original_keys
        ),
    })

    return book



def integrate_scientific_knowledge(book):
    """Populate chapters using reusable educational knowledge."""

    theory_available = 0
    mathematics_available = 0
    derivations_available = 0

    for topic_key, topic in book["topics"].items():

        knowledge = get_scientific_knowledge(topic_key)

        if knowledge is None:
            continue

        topic["educational_knowledge"] = knowledge

        topic["general_theory"] = {
            "status": "available",
            "editorial_status": knowledge["editorial_status"],
            "content": knowledge["theory"],
        }

        theory_available += 1

        mathematics = knowledge["mathematics"]

        topic["mathematical_content"] = {
            "status": (
                "available"
                if mathematics["equations"]
                else "pending"
            ),
            "editorial_status": knowledge["editorial_status"],
            "equations": mathematics["equations"],
            "derivations": mathematics["derivations"],
        }

        if mathematics["equations"]:
            mathematics_available += 1

        if mathematics["derivations"]:
            derivations_available += 1

        topic["scientific_references"] = (
            knowledge["reference_details"]
        )

        topic["educational_exercises"] = (
            knowledge["exercises"]
        )

    book["knowledge_library_version"] = (
        KNOWLEDGE_LIBRARY_VERSION
    )

    total = len(book["topics"])

    book["coverage"].update({
        "general_theory_available": theory_available,

        "mathematical_topics_available":
            mathematics_available,

        "topics_with_derivations":
            derivations_available,

        "topics_awaiting_theory":
            total - theory_available,

        "general_theory_coverage_percent": (
            round(100 * theory_available / total, 2)
            if total else 0.0
        ),
    })

    return book


def build_scientific_book(
    object_id,
    database_path=None,
    *,
    max_context_characters=1_000_000,
):
    """Construct a structured scientific book for one entity."""

    resolution = resolve_entity_research_topics(
        object_id,
        database_path=database_path,
    )

    entity = resolution["entity"]

    context = build_scientific_context(
        entity["canonical_name"],
        database_path=database_path,
        max_characters=max_context_characters,
    )

    if context["entity"]["object_id"] != object_id:
        raise ScientificChapterError(
            "Scientific context entity mismatch."
        )

    chapters, topics = build_chapter_index(
        resolution
    )

    plan = resolution["research_plan"]

    book = {
        "chapter_engine_version":
            CHAPTER_ENGINE_VERSION,

        "research_catalogue_version":
            RESEARCH_CATALOGUE_VERSION,

        "entity": entity,

        "resolution_status":
            resolution["status"],

        "review_required":
            resolution["review_required"],

        "scientific_context": context,

        "chapters": chapters,

        "topics": topics,

        "excluded_topics":
            plan["excluded_topics"] if plan else [],

        "conflicting_topics":
            plan["conflicting_topics"] if plan else [],

        "coverage": {
            "domain_count": len(chapters),
            "topic_count": len(topics),
            "general_theory_completed": 0,
            "object_specific_topics_completed": 0,
            "mathematical_topics_completed": 0,
            "scientific_content_complete": False,
        },

        "scientific_policy": {
            "relevance_is_not_observational_evidence": True,
            "general_theory_and_observations_are_separate": True,
            "missing_information_is_unknown": True,
            "invented_citations_are_prohibited": True,
        },
    }

    book = integrate_relationship_topics(book)

    book = integrate_scientific_knowledge(book)

    return normalize_context_value(book)
