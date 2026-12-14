"""Scientific research coverage regression tests."""

from datetime import datetime, timezone, timedelta

import pytest

from src.cosmic_discovery.research_coverage import (
    ResearchCoverageError,
    assess_strategy_coverage,
    summarize_strategy_coverage,
    identify_research_gaps,
    validate_coverage_parameters,
)


NOW = datetime(
    2026, 11, 28, 12, 0,
    tzinfo=timezone.utc
)

ENTITY = {
    "object_id": 3,
    "canonical_name": "Cygnus X-1",
}


def make_strategy():

    return {

        "strategy_key": "corona:entity_specific",

        "topic_key": "corona",

        "topic_name": "Corona physics",

        "scope": "entity_specific",

        "priority": "direct_classification",

        "query_key": "synthetic-query-key",

        "query": "synthetic query",

    }


def make_search(
    *,
    search_id=1,
    hours_old=1,
    count=5,
    screened=None
):

    time = NOW - timedelta(hours=hours_old)

    return {

        "search_id": search_id,

        "query_key": "synthetic-query-key",

        "search_query": "synthetic query",

        "metadata": {

            "entity": dict(ENTITY),

            "strategy_keys": [
                "corona:entity_specific"
            ],

        },

        "retrieval_time": time,

        "retrieved_at": time.isoformat(),

        "result_count": count,

        "publication_ids": set(range(1, count + 1)),

        "screening_counts": {

            "corona:entity_specific": {

                "complete_lexical_match": (

                    count

                    if screened is None

                    else screened

                ),

            },

        },

    }


def assess(history):

    return assess_strategy_coverage(

        make_strategy(),

        history,

        ENTITY,

        now=NOW,

        cache_hours=24,

    )


def test_never_searched():

    result = assess([])

    assert result["retrieval_status"] == "not_searched"

    assert result["freshness_status"] == "not_available"

    assert result["publication_count"] == 0


def test_successful_empty_search():

    result = assess([
        make_search(count=0)
    ])

    assert result["retrieval_status"] == (
        "no_publications_found"
    )

    assert result["freshness_status"] == "fresh"


def test_publication_candidates():

    result = assess([
        make_search()
    ])

    assert result["retrieval_status"] == (
        "candidates_available"
    )

    assert result["publication_count"] == 5

    assert not result["scientifically_verified"]


def test_stale_results_preserved():

    result = assess([
        make_search(hours_old=25)
    ])

    assert result["retrieval_status"] == (
        "candidates_available"
    )

    assert result["freshness_status"] == "stale"

    assert result["publication_count"] == 5


def test_incomplete_screening():

    result = assess([
        make_search(count=5, screened=3)
    ])

    assert result["retrieval_status"] == (
        "screening_incomplete"
    )


def test_latest_compatible_search_selected():

    result = assess([

        make_search(
            search_id=1,
            hours_old=3,
            count=5
        ),

        make_search(
            search_id=2,
            hours_old=1,
            count=2
        ),

    ])

    assert result["historical_search_count"] == 2

    assert result["latest_search_id"] == 2

    assert result["publication_count"] == 2


def test_incompatible_query_not_counted():

    search = make_search()

    search["search_query"] = "Different query"

    result = assess([search])

    assert result["retrieval_status"] == "not_searched"


def test_incompatible_entity_not_counted():

    search = make_search()

    search["metadata"]["entity"]["object_id"] = 99

    assert assess([search])["retrieval_status"] == (
        "not_searched"
    )


def test_future_timestamp_rejected():

    with pytest.raises(ResearchCoverageError):

        assess([
            make_search(hours_old=-1)
        ])


def test_empty_summary():

    result = summarize_strategy_coverage([])

    assert result["strategy_count"] == 0

    assert result["historical_search_coverage_percent"] == 0


def test_coverage_metrics_are_distinct():

    strategies = [

        assess([]),

        assess([
            make_search(count=0)
        ]),

        assess([
            make_search(hours_old=25)
        ]),

        assess([
            make_search()
        ]),

    ]

    summary = summarize_strategy_coverage(strategies)

    assert summary["strategy_count"] == 4

    assert summary["searched_strategy_count"] == 3

    assert summary["fresh_strategy_count"] == 2

    assert summary["strategies_with_candidates"] == 2

    assert summary["empty_search_count"] == 1

    assert summary["historical_search_coverage_percent"] == 75

    assert summary["fresh_search_coverage_percent"] == 50

    assert summary["candidate_coverage_percent"] == 50

    # Shared papers are not counted twice.

    assert summary["unique_candidate_publications"] == 5


@pytest.mark.parametrize(
    "status,expected_reason",
    [

        (
            "not_searched",
            "literature_search_required"
        ),

        (
            "no_publications_found",
            "alternative_search_required"
        ),

        (
            "screening_incomplete",
            "screening_review_required"
        ),

        (
            "candidates_available",
            "scientific_content_review_required"
        ),

    ]
)
def test_research_gap_identification(
    status,
    expected_reason
):

    item = assess([])

    item["retrieval_status"] = status

    gaps = identify_research_gaps([item])

    assert expected_reason in gaps[0]["reasons"]


@pytest.mark.parametrize(
    "max_results,cache_hours",
    [

        (0, 24),

        (101, 24),

        (True, 24),

        (5, 0),

        (5, 721),

        (5, None),

    ]
)
def test_invalid_parameters(
    max_results,
    cache_hours
):

    with pytest.raises(ResearchCoverageError):

        validate_coverage_parameters(
            max_results,
            cache_hours
        )

