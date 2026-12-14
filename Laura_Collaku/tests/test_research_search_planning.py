"""Scientific literature search planning regression tests."""

from copy import deepcopy

import pytest

from src.cosmic_discovery.research_inheritance import (
    resolve_classification_research_topics,
)

from src.cosmic_discovery.research_planning import (
    build_structured_research_plan,
)

from src.cosmic_discovery.research_search_planning import (
    SEARCH_SCOPES,
    ResearchSearchPlanningError,
    build_entity_search_terms,
    build_scientific_search_plan,
)


def make_plan(classification="Stellar-mass black hole"):

    resolution = resolve_classification_research_topics(
        classification
    )

    resolution["taxonomy_version"] = "1.0.0"

    return build_structured_research_plan({

        "entity": {
            "object_id": 1,
            "canonical_name": "Synthetic entity",
            "object_type": classification,
            "entity_kind": "object",
            "entity_kind_status": "resolved",
        },

        "status": "research_plan_resolved",

        "review_required": False,

        "classification_claims": [],

        "research_plan": resolution,

    })


def test_three_strategies_per_topic():

    plan = make_plan()

    result = build_scientific_search_plan(plan)

    assert len(result["search_strategies"]) == 66

    assert result["summary"]["research_task_count"] == 22

    assert result["summary"]["scope_counts"] == {
        scope: 22
        for scope in SEARCH_SCOPES
    }


def test_search_scope_separation():

    result = build_scientific_search_plan(
        make_plan()
    )

    strategies = {

        strategy["scope"]: strategy

        for strategy in result["search_strategies"]

        if strategy["topic_key"] == "kerr_spacetime"

    }

    foundation = strategies["scientific_foundations"]

    classification = strategies["classification_context"]

    entity = strategies["entity_specific"]

    assert len(foundation["query_term_groups"]) == 1

    assert classification["query_term_groups"][1] == [
        "Stellar-mass black hole"
    ]

    assert entity["query_term_groups"][1] == [
        "Synthetic entity"
    ]

    assert (
        foundation["query_term_groups"][0]
        == classification["query_term_groups"][0]
        == entity["query_term_groups"][0]
    )


@pytest.mark.parametrize("budget", [1, 5, 12, 30, 66, 100])
def test_search_budget(budget):

    result = build_scientific_search_plan(
        make_plan(),
        max_searches=budget
    )

    assert len(result["search_queue"]) == min(
        budget,
        66
    )

    assert (
        len(result["search_queue"])
        + len(result["deferred_strategies"])
        == 66
    )

    assert not (
        set(result["search_queue"])
        & set(result["deferred_strategies"])
    )


@pytest.mark.parametrize(
    "budget",
    [None, True, 0, -1, 101, 2.5, "12"]
)
def test_invalid_search_budget(budget):

    with pytest.raises(ResearchSearchPlanningError):

        build_scientific_search_plan(
            make_plan(),
            max_searches=budget
        )


def test_balanced_search_scopes():

    result = build_scientific_search_plan(
        make_plan(),
        max_searches=12
    )

    strategies = {

        item["strategy_key"]: item

        for item in result["search_strategies"]

    }

    scopes = [
        strategies[key]["scope"]
        for key in result["search_queue"]
    ]

    assert scopes == list(SEARCH_SCOPES) * 4


def test_direct_classification_priority():

    result = build_scientific_search_plan(
        make_plan(),
        max_searches=9
    )

    strategies = {

        item["strategy_key"]: item

        for item in result["search_strategies"]

    }

    for key in result["search_queue"]:

        assert strategies[key]["priority"] == (
            "direct_classification"
        )


def test_alias_normalization():

    terms = build_entity_search_terms(
        {"canonical_name": "M  31"},
        ["M 31", "Andromeda Galaxy", "andromeda galaxy"]
    )

    assert terms == [
        "M 31",
        "Andromeda Galaxy",
    ]


def test_aliases_not_invented():

    terms = build_entity_search_terms({
        "canonical_name": "Cygnus X-1 black hole"
    })

    assert terms == [
        "Cygnus X-1 black hole"
    ]


@pytest.mark.parametrize(
    "aliases",
    [
        "M31",
        [None],
        [""],
        [123],
        ["x" * 201],
        ["alias"] * 11,
    ]
)
def test_invalid_aliases(aliases):

    with pytest.raises(ResearchSearchPlanningError):

        build_entity_search_terms(
            {"canonical_name": "Synthetic entity"},
            aliases
        )


def test_review_required_blocks_search_queue():

    plan = make_plan()

    plan["review_required"] = True

    plan["status"] = "review_required"

    result = build_scientific_search_plan(plan)

    assert result["status"] == (
        "awaiting_scientific_review"
    )

    assert not result["search_queue"]

    assert len(result["deferred_strategies"]) == 66


def test_unclassified_entity_blocks_searches():

    plan = make_plan()

    plan["status"] = "awaiting_classification"

    plan["review_required"] = True

    plan["research_tasks"] = []

    result = build_scientific_search_plan(plan)

    assert result["status"] == "awaiting_classification"

    assert not result["search_strategies"]

    assert not result["search_queue"]


def test_excluded_topic_does_not_create_search():

    result = build_scientific_search_plan(
        make_plan()
    )

    assert all(
        strategy["topic_key"] != "equations_of_state"
        for strategy in result["search_strategies"]
    )


def test_entity_identity_requires_verification():

    result = build_scientific_search_plan(
        make_plan()
    )

    for strategy in result["search_strategies"]:

        assert strategy[
            "entity_identity_verification_required"
        ] == (strategy["scope"] == "entity_specific")

        assert not strategy["scientifically_verified"]

        assert not strategy[
            "entity_applicability_assessed"
        ]


def test_determinism_and_independence():

    plan = make_plan()

    original = deepcopy(plan)

    first = build_scientific_search_plan(plan)

    second = build_scientific_search_plan(plan)

    assert first == second

    first["search_strategies"][0][
        "query_term_groups"
    ].clear()

    first["search_queue"].clear()

    assert plan == original

    assert build_scientific_search_plan(plan) == second


def test_no_network_requests():

    result = build_scientific_search_plan(
        make_plan()
    )

    assert result["network_requests_performed"] == 0

    assert not result["scientifically_verified"]

