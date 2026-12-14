"""Plan bounded scientific research without executing searches."""

from collections import Counter, defaultdict

from .scientific_chapters import build_scientific_book

from .research_coverage import (
    get_entity_research_coverage,
)


SCHEDULER_VERSION = "1.0.0"


ACTION_PRIORITY = {
    "review_publications": 0,
    "review_publication_relevance": 1,
    "review_educational_draft": 2,
    "complete_screening": 3,
    "retrieve_literature": 4,
    "develop_alternative_query": 5,
    "review_query_planning": 6,
}


TOPIC_PRIORITY = {
    "direct_classification": 0,
    "inherited_context": 1,
    "relationship_context": 2,
}


def assess_foundation_strategy(strategy):
    """Identify the next prerequisite for scientific synthesis."""

    status = strategy["retrieval_status"]

    if status == "candidates_available":

        if strategy["screening_counts"]["complete_lexical_match"]:
            return "review_publications"

        return "review_publication_relevance"

    if status == "screening_incomplete":
        return "complete_screening"

    if status == "not_searched":
        return "retrieve_literature"

    if status == "no_publications_found":
        return "develop_alternative_query"

    raise ValueError(f"Unknown retrieval status: {status}")


def select_search_jobs(tasks, max_searches):
    """Deduplicate proposed searches and enforce the batch budget."""

    if type(max_searches) is not int or not 1 <= max_searches <= 100:
        raise ValueError("max_searches must be between 1 and 100.")

    jobs = {}

    for task in tasks:

        if task["action"] != "retrieve_literature":
            continue

        key = task["query_key"]

        if key not in jobs:

            jobs[key] = {
                "query_key": key,
                "strategy_keys": [],
                "topic_keys": [],
                "status": "pending_execution",
            }

        job = jobs[key]

        if task["strategy_key"] not in job["strategy_keys"]:
            job["strategy_keys"].append(task["strategy_key"])

        if task["topic_key"] not in job["topic_keys"]:
            job["topic_keys"].append(task["topic_key"])

    ordered = list(jobs.values())

    return (
        ordered[:max_searches],
        ordered[max_searches:],
    )


def build_research_schedule(book, research, *, max_searches=3):
    """Construct a prioritized general-theory research schedule."""

    if type(max_searches) is not int or not 1 <= max_searches <= 100:
        raise ValueError("max_searches must be between 1 and 100.")

    if (
        book["entity"]["object_id"]
        != research["entity"]["object_id"]
    ):
        raise ValueError("Scientific research entity mismatch.")

    foundations = defaultdict(list)

    for strategy in research["strategy_coverage"]:

        if strategy["scope"] == "scientific_foundations":

            foundations[strategy["topic_key"]].append(
                strategy
            )

    tasks = []

    for key, topic in sorted(book["topics"].items()):

        knowledge = topic.get("educational_knowledge") or {}

        theory_available = (
            topic["general_theory"]["status"] == "available"
        )

        strategies = foundations[key]

        task = {
            "topic_key": key,
            "topic_name": topic["topic_name"],
            "scope": "scientific_foundations",
            "theory_available": theory_available,
            "strategy_key": None,
            "query_key": None,
            "publication_ids": [],
            "priority": "relationship_context",
            "scientifically_verified": False,
        }

        if strategies:

            task["priority"] = min(
                (item["priority"] for item in strategies),
                key=lambda value: TOPIC_PRIORITY[value],
            )

        if theory_available:

            if knowledge.get("editorial_status") == "approved":
                continue

            task["action"] = "review_educational_draft"

        elif not strategies:

            task["action"] = "review_query_planning"

        else:

            selected = min(
                strategies,
                key=lambda item: (
                    ACTION_PRIORITY[
                        assess_foundation_strategy(item)
                    ],
                    item["strategy_key"],
                ),
            )

            task.update({
                "action": assess_foundation_strategy(selected),
                "strategy_key": selected["strategy_key"],
                "query_key": selected["query_key"],
                "publication_ids": list(
                    selected["publication_ids"]
                ),
                "freshness_status": selected["freshness_status"],
            })

        tasks.append(task)

    tasks.sort(
        key=lambda task: (
            ACTION_PRIORITY[task["action"]],
            TOPIC_PRIORITY[task["priority"]],
            task["topic_key"],
        )
    )

    blocked = bool(
        book["review_required"]
        or research["review_required"]
    )

    queue, deferred = select_search_jobs(
        tasks,
        max_searches,
    )

    if blocked:
        deferred = queue + deferred
        queue = []

    for job in deferred:

        job["status"] = (
            "blocked_scientific_review"
            if blocked
            else "deferred_budget"
        )

    action_counts = Counter(
        task["action"]
        for task in tasks
    )

    return {
        "scheduler_version": SCHEDULER_VERSION,
        "entity": book["entity"],
        "scope": "scientific_foundations",
        "review_required": blocked,
        "automated_research_blocked": blocked,
        "search_budget": max_searches,
        "research_tasks": tasks,
        "execution_queue": queue,
        "deferred_searches": deferred,

        "summary": {
            "research_task_count": len(tasks),
            "action_counts": dict(sorted(action_counts.items())),
            "queued_unique_searches": len(queue),
            "deferred_unique_searches": len(deferred),
        },

        "scientifically_verified": False,
        "network_requests_performed": 0,
        "ai_requests_performed": 0,
    }


def schedule_entity_research(
    object_id,
    *,
    aliases=None,
    max_searches=3,
    max_results=5,
    cache_hours=24,
    database_path=None,
):
    """Generate a read-only scientific research schedule."""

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

    return build_research_schedule(
        book,
        research,
        max_searches=max_searches,
    )
