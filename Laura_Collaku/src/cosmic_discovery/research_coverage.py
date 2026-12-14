"""Scientific literature coverage and research gap assessment."""

import json

from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta

from .research_queries import generate_entity_query_plan

from .research_resolution import research_read_connection

from .research_library import require_library_schema

from .research_publication_screening import SCREENING_VERSION


COVERAGE_VERSION = "1.0.0"

SCOPES = (
    "entity_specific",
    "classification_context",
    "scientific_foundations",
)

SCREENING_STATUSES = (
    "complete_lexical_match",
    "partial_lexical_match",
    "no_lexical_match",
)


class ResearchCoverageError(ValueError):
    """Invalid scientific research coverage operation."""


# ============================================================
# SCIENTIFIC COVERAGE CONFIGURATION
# ============================================================


def validate_coverage_parameters(max_results, cache_hours):

    if (
        type(max_results) is not int
        or not 1 <= max_results <= 100
    ):

        raise ResearchCoverageError(
            "max_results must be an integer from 1 to 100."
        )

    if (
        type(cache_hours) is not int
        or not 1 <= cache_hours <= 720
    ):

        raise ResearchCoverageError(
            "cache_hours must be an integer from 1 to 720."
        )


# ============================================================
# RETRIEVE SCIENTIFIC SEARCH HISTORY
# ============================================================


def load_search_history(connection, object_id, max_results):
    """Load historical retrievals and screening statistics."""

    searches = {}

    rows = connection.execute(
        """
        SELECT *
        FROM specialized_literature_searches
        WHERE object_id = ?
          AND requested_limit = ?
          AND provider = 'arxiv'
        ORDER BY search_id
        """,
        (object_id, max_results)
    )

    for row in rows:

        record = dict(row)

        record["metadata"] = json.loads(
            record["search_metadata"]
        )

        record["retrieval_time"] = datetime.fromisoformat(
            record["retrieved_at"]
        )

        if record["retrieval_time"].tzinfo is None:

            raise ResearchCoverageError(
                "Retrieval timestamp lacks timezone information."
            )

        record["screening_counts"] = defaultdict(Counter)

        record["publication_ids"] = set()

        record["result_ids"] = set()

        searches[record["search_id"]] = record

    results = connection.execute(
        """
        SELECT
            r.search_id,
            r.result_id,
            r.publication_id
        FROM specialized_literature_results AS r
        JOIN specialized_literature_searches AS s
            ON s.search_id = r.search_id
        WHERE s.object_id = ?
          AND s.requested_limit = ?
          AND s.provider = 'arxiv'
        """,
        (object_id, max_results)
    )

    for row in results:

        search = searches[row["search_id"]]

        search["publication_ids"].add(
            row["publication_id"]
        )

        search["result_ids"].add(
            row["result_id"]
        )

    screenings = connection.execute(
        """
        SELECT
            r.search_id,
            screening.strategy_key,
            screening.screening_status,
            COUNT(*) AS assessment_count

        FROM specialized_literature_screenings AS screening

        JOIN specialized_literature_results AS r
            ON r.result_id = screening.result_id

        JOIN specialized_literature_searches AS s
            ON s.search_id = r.search_id

        WHERE s.object_id = ?
          AND s.requested_limit = ?
          AND s.provider = 'arxiv'
          AND screening.screening_version = ?

        GROUP BY
            r.search_id,
            screening.strategy_key,
            screening.screening_status
        """,
        (
            object_id,
            max_results,
            SCREENING_VERSION
        )
    )

    for row in screenings:

        searches[row["search_id"]]["screening_counts"][
            row["strategy_key"]
        ][
            row["screening_status"]
        ] = row["assessment_count"]

    for search in searches.values():

        if len(search["result_ids"]) != search["result_count"]:

            raise ResearchCoverageError(
                "Incomplete stored scientific retrieval: "
                f"{search['search_id']}"
            )

    return list(searches.values())


# ============================================================
# INDIVIDUAL SCIENTIFIC STRATEGY COVERAGE
# ============================================================


def assess_strategy_coverage(
    strategy,
    history,
    entity,
    *,
    now,
    cache_hours
):
    """Assess compatible retrieval history for one strategy."""

    compatible = [

        search

        for search in history

        if search["query_key"] == strategy["query_key"]

        and search["search_query"] == strategy["query"]

        and search["metadata"]["entity"] == entity

        and strategy["strategy_key"]
            in search["metadata"]["strategy_keys"]

    ]

    result = {

        "strategy_key": strategy["strategy_key"],

        "topic_key": strategy["topic_key"],

        "topic_name": strategy["topic_name"],

        "scope": strategy["scope"],

        "priority": strategy["priority"],

        "query_key": strategy["query_key"],

        "retrieval_status": "not_searched",

        "freshness_status": "not_available",

        "latest_search_id": None,

        "latest_retrieval_at": None,

        "historical_search_count": len(compatible),

        "publication_count": 0,

        "unique_publication_count": 0,

        "publication_ids": [],

        "screening_counts": {

            status: 0

            for status in SCREENING_STATUSES

        },

        "scientific_evidence_status": "not_assessed",

        "scientifically_verified": False,

    }

    if not compatible:

        return result

    latest = max(
        compatible,
        key=lambda search: (
            search["retrieval_time"],
            search["search_id"],
        )
    )

    if latest["retrieval_time"] > now:

        raise ResearchCoverageError(
            "Scientific retrieval timestamp is in the future."
        )

    cutoff = now - timedelta(hours=cache_hours)

    counts = latest["screening_counts"].get(
        strategy["strategy_key"],
        {}
    )

    result["latest_search_id"] = latest["search_id"]

    result["latest_retrieval_at"] = latest["retrieved_at"]

    result["publication_count"] = latest["result_count"]

    result["publication_ids"] = sorted(
        latest["publication_ids"]
    )

    result["unique_publication_count"] = len(
        latest["publication_ids"]
    )

    result["freshness_status"] = (

        "fresh"

        if latest["retrieval_time"] >= cutoff

        else "stale"

    )

    result["screening_counts"].update(counts)

    if sum(counts.values()) != latest["result_count"]:

        result["retrieval_status"] = "screening_incomplete"

    elif latest["result_count"] == 0:

        result["retrieval_status"] = "no_publications_found"

    else:

        result["retrieval_status"] = "candidates_available"

    return result


# ============================================================
# AGGREGATE SCIENTIFIC COVERAGE
# ============================================================


def summarize_strategy_coverage(strategies):
    """Summarize search completion separately from evidence."""

    total = len(strategies)

    searched = sum(

        item["retrieval_status"] != "not_searched"

        for item in strategies

    )

    fresh = sum(

        item["freshness_status"] == "fresh"

        for item in strategies

    )

    candidates = sum(

        item["retrieval_status"] == "candidates_available"

        for item in strategies

    )

    empty = sum(

        item["retrieval_status"] == "no_publications_found"

        for item in strategies

    )

    incomplete = sum(

        item["retrieval_status"] == "screening_incomplete"

        for item in strategies

    )

    unique_publications = {

        publication_id

        for item in strategies

        for publication_id in item["publication_ids"]

    }

    return {

        "strategy_count": total,

        "searched_strategy_count": searched,

        "not_searched_count": total - searched,

        "fresh_strategy_count": fresh,

        "stale_strategy_count": searched - fresh,

        "strategies_with_candidates": candidates,

        "empty_search_count": empty,

        "incomplete_screening_count": incomplete,

        "unique_candidate_publications": len(
            unique_publications
        ),

        "historical_search_coverage_percent": (

            100 * searched / total

            if total else 0.0

        ),

        "fresh_search_coverage_percent": (

            100 * fresh / total

            if total else 0.0

        ),

        "candidate_coverage_percent": (

            100 * candidates / total

            if total else 0.0

        ),

        "scientific_evidence_status": "not_assessed",

    }


# ============================================================
# SCIENTIFIC KNOWLEDGE GAP IDENTIFICATION
# ============================================================


def identify_research_gaps(strategies):
    """Identify actionable literature gaps without rejecting science."""

    gaps = []

    for item in strategies:

        reasons = []

        status = item["retrieval_status"]

        if status == "not_searched":

            reasons.append("literature_search_required")

        elif status == "no_publications_found":

            reasons.append("alternative_search_required")

        elif status == "screening_incomplete":

            reasons.append("screening_review_required")

        elif status == "candidates_available":

            if not item["screening_counts"][
                "complete_lexical_match"
            ]:

                reasons.append(
                    "terminology_or_relevance_review_required"
                )

            reasons.append("scientific_content_review_required")

        if item["freshness_status"] == "stale":

            reasons.append("retrieval_refresh_eligible")

        if reasons:

            gaps.append({

                "strategy_key": item["strategy_key"],

                "topic_key": item["topic_key"],

                "topic_name": item["topic_name"],

                "scope": item["scope"],

                "priority": item["priority"],

                "reasons": reasons,

            })

    return gaps


# ============================================================
# PUBLIC SCIENTIFIC COVERAGE INTERFACE
# ============================================================


def get_entity_research_coverage(
    object_id,
    *,
    aliases=None,
    max_results=5,
    cache_hours=24,
    database_path=None
):
    """Evaluate the complete compiled scientific investigation."""

    validate_coverage_parameters(
        max_results,
        cache_hours
    )

    plan = generate_entity_query_plan(

        object_id,

        aliases=aliases,

        max_searches=100,

        database_path=database_path,

    )

    with research_read_connection(
        database_path
    ) as connection:

        require_library_schema(connection)

        history = load_search_history(

            connection,

            object_id,

            max_results,

        )

    now = datetime.now(timezone.utc)

    strategies = [

        assess_strategy_coverage(

            strategy,

            history,

            plan["entity"],

            now=now,

            cache_hours=cache_hours,

        )

        for strategy in plan["compiled_queries"]

    ]

    topics = defaultdict(list)

    for strategy in strategies:

        topics[strategy["topic_key"]].append(strategy)

    topic_coverage = [

        {

            "topic_key": key,

            "topic_name": items[0]["topic_name"],

            **summarize_strategy_coverage(items),

        }

        for key, items in sorted(topics.items())

    ]

    scope_coverage = {

        scope: summarize_strategy_coverage([

            strategy

            for strategy in strategies

            if strategy["scope"] == scope

        ])

        for scope in SCOPES

    }

    return {

        "coverage_version": COVERAGE_VERSION,

        "entity": plan["entity"],

        "planning_status": plan["status"],

        "review_required": plan["review_required"],

        "assessed_at": now.isoformat(),

        "cache_hours": cache_hours,

        "max_results": max_results,

        "summary": summarize_strategy_coverage(
            strategies
        ),

        "topic_coverage": topic_coverage,

        "scope_coverage": scope_coverage,

        "strategy_coverage": strategies,

        "research_gaps": identify_research_gaps(
            strategies
        ),

        "scientifically_verified": False,

        "network_requests_performed": 0,

    }

