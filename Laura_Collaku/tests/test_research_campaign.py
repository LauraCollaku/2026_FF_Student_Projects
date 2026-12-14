"""Regression tests for progressive research campaigns."""

import pytest

from src.cosmic_discovery.research_campaign import (
    ResearchCampaignError,
    validate_batch_budget,
    assess_campaign_progress,
)


def make_plan():

    return {

        "status": "ready_for_execution",

        "compiled_queries": [
            {"strategy_key": "strategy_a"},
            {"strategy_key": "strategy_b"},
            {"strategy_key": "strategy_c"},
            {"strategy_key": "strategy_d"},
        ],

        "execution_queue": [

            {
                "query_key": "query_a",
                "strategy_keys": [
                    "strategy_a",
                    "strategy_b",
                ],
            },

            {
                "query_key": "query_b",
                "strategy_keys": [
                    "strategy_c",
                ],
            },

            {
                "query_key": "query_c",
                "strategy_keys": [
                    "strategy_d",
                ],
            },

        ],

        "deferred_strategies": [],

    }


def test_empty_campaign_progress():

    result = assess_campaign_progress(
        make_plan(),
        {}
    )

    assert result["status"] == "research_pending"

    assert result["summary"]["pending_query_count"] == 3

    assert result["summary"][
        "retrieval_completion_percent"
    ] == 0


def test_duplicate_query_strategy_coverage():

    result = assess_campaign_progress(

        make_plan(),

        {
            "query_a": {
                "result_count": 5,
            }
        }

    )

    assert result["summary"]["fresh_query_count"] == 1

    assert result["summary"][
        "completed_strategy_count"
    ] == 2

    assert result["summary"][
        "retrieval_completion_percent"
    ] == 50


def test_empty_result_is_completed_search():

    result = assess_campaign_progress(

        make_plan(),

        {
            "query_a": {
                "result_count": 0,
            }
        }

    )

    assert result["summary"][
        "fresh_empty_search_count"
    ] == 1

    assert result["summary"][
        "fresh_nonempty_search_count"
    ] == 0

    assert result["summary"]["pending_query_count"] == 2


def test_pending_search_order():

    result = assess_campaign_progress(

        make_plan(),

        {
            "query_b": {
                "result_count": 5,
            }
        }

    )

    assert [

        job["query_key"]

        for job in result["pending_jobs"]

    ] == ["query_a", "query_c"]


def test_complete_campaign():

    result = assess_campaign_progress(

        make_plan(),

        {
            "query_a": {"result_count": 5},
            "query_b": {"result_count": 0},
            "query_c": {"result_count": 3},
        }

    )

    assert result["status"] == "all_searches_fresh"

    assert result["summary"][
        "retrieval_completion_percent"
    ] == 100

    assert not result["scientifically_verified"]


def test_deferred_strategies_not_counted_as_complete():

    plan = make_plan()

    plan["deferred_strategies"] = ["strategy_d"]

    plan["execution_queue"].pop()

    result = assess_campaign_progress(

        plan,

        {
            "query_a": {"result_count": 5},
            "query_b": {"result_count": 5},
        }

    )

    assert result["status"] == (
        "scheduled_portion_complete"
    )

    assert result["summary"][
        "retrieval_completion_percent"
    ] == 75


@pytest.mark.parametrize(
    "budget",
    [None, True, 0, -1, 13, 2.5, "3"]
)
def test_invalid_batch_budget(budget):

    with pytest.raises(ResearchCampaignError):

        validate_batch_budget(budget)


@pytest.mark.parametrize(
    "budget",
    [1, 3, 12]
)
def test_valid_batch_budget(budget):

    validate_batch_budget(budget)

