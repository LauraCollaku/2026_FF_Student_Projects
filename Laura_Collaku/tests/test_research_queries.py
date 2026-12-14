"""Regression tests for specialized scientific arXiv queries."""

from copy import deepcopy
from urllib.parse import urlencode, parse_qs

import pytest

from src.cosmic_discovery.research_queries import (
    ResearchQueryError,
    compile_arxiv_phrase,
    compile_arxiv_term_group,
    compile_arxiv_query,
    compile_search_strategy,
    compile_scientific_search_plan,
    build_query_identity,
)


# ============================================================
# QUERY SYNTAX
# ============================================================


def test_title_and_abstract_search():

    assert compile_arxiv_phrase("Kerr spacetime") == (
        '(ti:"Kerr spacetime" OR abs:"Kerr spacetime")'
    )


def test_whitespace_normalization():

    assert compile_arxiv_phrase(
        "  Cygnus   X-1  "
    ) == compile_arxiv_phrase(
        "Cygnus X-1"
    )


def test_alternative_terms():

    result = compile_arxiv_term_group([
        "Kerr spacetime",
        "Rotating black hole",
    ])

    assert 'ti:"Kerr spacetime"' in result

    assert 'abs:"Rotating black hole"' in result

    assert " AND " not in result


def test_required_term_groups():

    result = compile_arxiv_query([
        ["Kerr spacetime", "Frame dragging"],
        ["Cygnus X-1"],
    ])

    assert " AND " in result

    assert 'ti:"Cygnus X-1"' in result

    assert 'abs:"Kerr spacetime"' in result

    assert 'abs:"Frame dragging"' in result


def test_duplicate_terms_removed():

    assert compile_arxiv_term_group([
        "Kerr spacetime",
        "kerr spacetime",
        "Kerr spacetime",
    ]) == compile_arxiv_term_group([
        "Kerr spacetime"
    ])


def test_deterministic_query_order():

    first = compile_arxiv_query([
        ["Kerr spacetime", "Frame dragging"],
        ["Cygnus X-1"],
    ])

    second = compile_arxiv_query([
        ["Cygnus X-1"],
        ["Frame dragging", "Kerr spacetime"],
    ])

    assert first == second

    assert build_query_identity(first) == (
        build_query_identity(second)
    )


def test_special_astronomical_names():

    for name in (
        "PSR B1919+21",
        "Sgr A*",
        "M 31",
        "HD 226868",
        "Cygnus X-1",
    ):

        query = compile_arxiv_query([[name]])

        encoded = urlencode({
            "search_query": query
        })

        assert parse_qs(encoded)["search_query"] == [
            query
        ]

        assert name in query


@pytest.mark.parametrize(
    "term",
    [
        None,
        123,
        "",
        "   ",
        "x" * 201,
        'unsafe" OR all:physics',
        "unsafe\\phrase",
        "line\nbreak",
        "control\x00character",
    ]
)
def test_invalid_query_phrases(term):

    with pytest.raises(ResearchQueryError):

        compile_arxiv_phrase(term)


@pytest.mark.parametrize(
    "groups",
    [
        None,
        [],
        "physics",
        [[]],
        [["physics"], ["astronomy"], ["chemistry"]],
    ]
)
def test_invalid_term_groups(groups):

    with pytest.raises(ResearchQueryError):

        compile_arxiv_query(groups)


def test_excessive_query_length():

    terms = [

        f"{index} " + "x" * 195

        for index in range(30)

    ]

    with pytest.raises(
        ResearchQueryError,
        match="length"
    ):

        compile_arxiv_query([terms])


# ============================================================
# SYNTHETIC SCIENTIFIC STRATEGIES
# ============================================================


def make_strategy(
    topic="kerr_spacetime",
    scope="entity_specific"
):

    groups = [["Kerr spacetime"]]

    if scope == "entity_specific":

        groups.append(["Cygnus X-1"])

    elif scope == "classification_context":

        groups.append(["Black hole"])

    return {

        "strategy_key": f"{topic}:{scope}",

        "task_key": topic,

        "topic_key": topic,

        "topic_name": "Synthetic scientific topic",

        "scope": scope,

        "priority": "direct_classification",

        "scientific_domain_keys": [
            "general_relativity"
        ],

        "source_preferences": [
            "scientific_publication"
        ],

        "query_term_groups": groups,

        "queue_status": "queued",

        "entity_identity_verification_required":
            scope == "entity_specific",

    }


def make_search_plan(strategies):

    return {

        "entity": {
            "object_id": 1,
            "canonical_name": "Synthetic entity",
        },

        "search_planning_version": "1.0.0",

        "status": "ready_for_search",

        "review_required": False,

        "search_budget": 12,

        "search_strategies": strategies,

        "search_queue": [

            item["strategy_key"]

            for item in strategies

            if item["queue_status"] == "queued"

        ],

        "deferred_strategies": [

            item["strategy_key"]

            for item in strategies

            if item["queue_status"] == "deferred"

        ],

    }


@pytest.mark.parametrize(
    "scope",
    [
        "scientific_foundations",
        "classification_context",
        "entity_specific",
    ]
)
def test_compile_all_scientific_scopes(scope):

    strategy = make_strategy(scope=scope)

    result = compile_search_strategy(strategy)

    assert result["provider"] == "arxiv"

    assert result["scope"] == scope

    assert result["status"] == "compiled"

    assert not result["scientifically_verified"]

    assert result[
        "entity_identity_verification_required"
    ] == (scope == "entity_specific")

    if scope == "scientific_foundations":

        assert " AND " not in result["query"]

        assert "Cygnus X-1" not in result["query"]

    else:

        assert " AND " in result["query"]


def test_inconsistent_scope_rejected():

    strategy = make_strategy()

    strategy["query_term_groups"].pop()

    with pytest.raises(ResearchQueryError):

        compile_search_strategy(strategy)


def test_identity_verification_preserved():

    strategy = make_strategy()

    strategy[
        "entity_identity_verification_required"
    ] = False

    with pytest.raises(ResearchQueryError):

        compile_search_strategy(strategy)


# ============================================================
# EXECUTION QUEUE
# ============================================================


def test_identical_searches_combined():

    plan = make_search_plan([

        make_strategy("kerr_spacetime"),

        make_strategy("frame_dragging"),

    ])

    result = compile_scientific_search_plan(plan)

    summary = result["summary"]

    assert summary["compiled_strategy_count"] == 2

    assert summary["unique_execution_count"] == 1

    assert summary["duplicate_executions_avoided"] == 1

    job = result["execution_queue"][0]

    assert len(job["strategy_keys"]) == 2

    assert set(job["topic_keys"]) == {
        "kerr_spacetime",
        "frame_dragging",
    }


def test_different_searches_remain_separate():

    plan = make_search_plan([

        make_strategy(
            scope="scientific_foundations"
        ),

        make_strategy(
            scope="entity_specific"
        ),

    ])

    result = compile_scientific_search_plan(plan)

    assert len(result["execution_queue"]) == 2


def test_deferred_queries_not_executed():

    first = make_strategy("kerr_spacetime")

    second = make_strategy("frame_dragging")

    second["queue_status"] = "deferred"

    plan = make_search_plan([first, second])

    result = compile_scientific_search_plan(plan)

    assert len(result["compiled_queries"]) == 2

    assert len(result["execution_queue"]) == 1

    assert result["execution_queue"][0][
        "strategy_keys"
    ] == [first["strategy_key"]]


def test_review_required_blocks_execution():

    strategy = make_strategy()

    strategy["queue_status"] = "deferred"

    plan = make_search_plan([strategy])

    plan["review_required"] = True

    plan["status"] = "awaiting_scientific_review"

    result = compile_scientific_search_plan(plan)

    assert not result["execution_queue"]

    assert result["status"] == (
        "awaiting_scientific_review"
    )


def test_invalid_review_queue_rejected():

    plan = make_search_plan([make_strategy()])

    plan["review_required"] = True

    with pytest.raises(ResearchQueryError):

        compile_scientific_search_plan(plan)


def test_budget_protection():

    plan = make_search_plan([

        make_strategy("topic_a"),

        make_strategy("topic_b"),

    ])

    plan["search_budget"] = 1

    with pytest.raises(ResearchQueryError):

        compile_scientific_search_plan(plan)


def test_duplicate_strategy_rejected():

    plan = make_search_plan([

        make_strategy(),

        make_strategy(),

    ])

    with pytest.raises(ResearchQueryError):

        compile_scientific_search_plan(plan)


def test_unknown_queued_strategy_rejected():

    plan = make_search_plan([make_strategy()])

    plan["search_queue"] = ["unknown_strategy"]

    with pytest.raises(ResearchQueryError):

        compile_scientific_search_plan(plan)


def test_reproducibility_and_independence():

    plan = make_search_plan([make_strategy()])

    original = deepcopy(plan)

    first = compile_scientific_search_plan(plan)

    second = compile_scientific_search_plan(plan)

    assert first == second

    first["execution_queue"][0][
        "strategy_keys"
    ].clear()

    first["compiled_queries"][0][
        "query_term_groups"
    ].clear()

    assert plan == original

    assert compile_scientific_search_plan(plan) == second


def test_no_external_search_executed():

    plan = make_search_plan([make_strategy()])

    result = compile_scientific_search_plan(plan)

    assert result["network_requests_performed"] == 0

    assert not result["scientifically_verified"]

