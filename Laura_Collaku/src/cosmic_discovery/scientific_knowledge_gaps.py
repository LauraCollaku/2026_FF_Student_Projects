"""Coordinate educational knowledge and literature coverage."""

from collections import Counter, defaultdict

from .scientific_chapters import build_scientific_book
from .research_coverage import get_entity_research_coverage


KNOWLEDGE_GAP_VERSION = "1.0.0"


def assess_topic_gap(topic_key, topic, strategies, research_gaps):
    """Determine next actions without executing research."""

    theory_available = (
        topic["general_theory"]["status"] == "available"
    )

    mathematics = topic["mathematical_content"]

    equations_available = bool(mathematics["equations"])
    derivations_available = bool(mathematics["derivations"])

    knowledge = topic.get("educational_knowledge") or {}

    editorial_status = knowledge.get(
        "editorial_status",
        "not_available",
    )

    publication_ids = {
        publication_id
        for strategy in strategies
        for publication_id in strategy["publication_ids"]
    }

    actions = []

    if not theory_available:

        if not strategies:
            actions.append("query_planning_review_required")

        elif publication_ids:
            actions.append("scientific_publication_review_required")

        elif any(
            strategy["retrieval_status"] == "not_searched"
            for strategy in strategies
        ):
            actions.append("literature_retrieval_required")

        elif any(
            strategy["retrieval_status"] == "screening_incomplete"
            for strategy in strategies
        ):
            actions.append("screening_review_required")

        else:
            actions.append("alternative_literature_search_required")

        actions.append("educational_synthesis_required")

    elif editorial_status != "approved":
        actions.append("educational_content_review_required")

    if not equations_available:
        actions.append("mathematical_content_assessment_required")

    if not derivations_available:
        actions.append("derivation_assessment_required")

    if not topic["scientific_references"]:
        actions.append("reference_assessment_required")

    if not topic["educational_exercises"]:
        actions.append("exercise_development_required")

    return {
        "topic_key": topic_key,
        "topic_name": topic["topic_name"],
        "theory_available": theory_available,
        "equations_available": equations_available,
        "derivations_available": derivations_available,
        "editorial_status": editorial_status,
        "literature_strategy_count": len(strategies),
        "candidate_publication_ids": sorted(publication_ids),
        "candidate_publication_count": len(publication_ids),
        "literature_gaps": research_gaps,
        "recommended_actions": actions,
        "scientifically_verified": False,
    }


def combine_knowledge_coverage(book, research):
    """Combine educational and literature assessments."""

    if (
        book["entity"]["canonical_name"]
        != research["entity"]["canonical_name"]
    ):
        raise ValueError("Coverage entity mismatch.")

    strategies_by_topic = defaultdict(list)

    for strategy in research["strategy_coverage"]:
        strategies_by_topic[strategy["topic_key"]].append(
            strategy
        )

    gaps_by_topic = defaultdict(list)

    for gap in research["research_gaps"]:
        gaps_by_topic[gap["topic_key"]].append(gap)

    topics = {}

    for key, topic in sorted(book["topics"].items()):

        topics[key] = assess_topic_gap(
            key,
            topic,
            strategies_by_topic[key],
            gaps_by_topic[key],
        )

    counts = Counter(
        action
        for topic in topics.values()
        for action in topic["recommended_actions"]
    )

    total = len(topics)

    available = sum(
        topic["theory_available"]
        for topic in topics.values()
    )

    review_required = bool(
        book["review_required"]
        or research["review_required"]
    )

    return {
        "knowledge_gap_version": KNOWLEDGE_GAP_VERSION,
        "entity": book["entity"],
        "review_required": review_required,
        "automated_research_blocked": review_required,
        "topics": topics,
        "summary": {
            "total_topics": total,
            "topics_with_theory": available,
            "topics_without_theory": total - available,
            "topics_without_compiled_strategies": sum(
                topic["literature_strategy_count"] == 0
                for topic in topics.values()
            ),
            "topics_with_candidate_publications": sum(
                topic["candidate_publication_count"] > 0
                for topic in topics.values()
            ),
            "educational_coverage_percent": (
                100 * available / total if total else 0.0
            ),
            "recommended_action_counts": dict(sorted(counts.items())),
        },
        "scientifically_verified": False,
        "network_requests_performed": 0,
    }


def build_knowledge_gap_report(
    object_id,
    *,
    aliases=None,
    max_results=5,
    cache_hours=24,
    database_path=None,
):
    """Construct a read-only scientific knowledge gap report."""

    book = build_scientific_book(
        object_id,
        database_path=database_path,
    )

    research = get_entity_research_coverage(
        object_id,
        aliases=aliases,
        max_results=max_results,
        cache_hours=cache_hours,
        database_path=database_path,
    )

    return combine_knowledge_coverage(book, research)
