"""Offline regression tests for AI spending protection."""

import json
import sqlite3

from contextlib import closing

import pytest

from src.cosmic_discovery.ai_cache import get_cache_summary

from src.cosmic_discovery.ai_openai import (
    prepare_openai_request,
)

from src.cosmic_discovery.ai_provider import (
    InvalidAIResponseError,
    GenerationNotAuthorizedError,
)

from src.cosmic_discovery.ai_budget import (
    calculate_cost_microusd,
    estimate_request_cost,
    execute_budgeted_openai_request,
    get_spending_summary,
    BudgetExceededError,
    PreviousAttemptError,
)


class MockOpenAI:

    name = "openai"

    def __init__(self):

        self.call_count = 0

        self.response = {
            "status": "completed",
            "text": "The gravitational radius is GM/c^2.",
            "usage": {
                "input_tokens": 100,
                "output_tokens": 80,
                "reasoning_tokens": 30,
            },
        }

    def generate(self, model, payload):

        self.call_count += 1

        return self.response


@pytest.fixture
def settings(tmp_path):

    return {
        "cache_path": tmp_path / "cache.sqlite3",
        "ledger_path": tmp_path / "spending.sqlite3",
        "budget_microusd": 100000,
        "input_price_per_million": "2",
        "output_price_per_million": "10",
    }


def make_request(topic="Gravitational radius"):

    return prepare_openai_request(
        "mock-model",
        "Explain the scientific concept.",
        topic,
        max_output_tokens=2048,
    )


def test_exact_monetary_calculation():

    assert calculate_cost_microusd(
        100, 80, "2", "10"
    ) == 1000


def test_fractional_cost_rounded_up():

    assert calculate_cost_microusd(
        1, 0, "0.15", "1"
    ) == 1


def test_reasoning_tokens_not_counted_twice(settings):

    provider = MockOpenAI()

    result = execute_budgeted_openai_request(
        make_request(),
        provider,
        allow_generation=True,
        **settings,
    )

    assert result["spending_summary"][
        "reported_cost_microusd"
    ] == 1000


def test_positive_cost_estimate():

    estimate = estimate_request_cost(
        make_request()["payload"],
        "2",
        "10",
    )

    assert estimate["reserved_cost_microusd"] > 0

    assert not estimate[
        "estimate_is_guaranteed_upper_bound"
    ]


def test_unauthorized_generation_blocked(settings):

    provider = MockOpenAI()

    with pytest.raises(GenerationNotAuthorizedError):

        execute_budgeted_openai_request(
            make_request(),
            provider,
            **settings,
        )

    assert provider.call_count == 0

    assert not settings["ledger_path"].exists()


def test_zero_budget_blocks_generation(settings):

    provider = MockOpenAI()

    settings["budget_microusd"] = 0

    with pytest.raises(BudgetExceededError):

        execute_budgeted_openai_request(
            make_request(),
            provider,
            allow_generation=True,
            **settings,
        )

    assert provider.call_count == 0


def test_generation_recorded(settings):

    provider = MockOpenAI()

    result = execute_budgeted_openai_request(
        make_request(),
        provider,
        allow_generation=True,
        **settings,
    )

    totals = result["spending_summary"]

    assert provider.call_count == 1

    assert totals["attempt_count"] == 1

    assert totals["reported_cost_microusd"] == 1000

    assert totals["reserved_cost_microusd"] == 0


def test_cache_hits_do_not_increase_spending(settings):

    provider = MockOpenAI()

    request = make_request()

    execute_budgeted_openai_request(
        request,
        provider,
        allow_generation=True,
        **settings,
    )

    settings["budget_microusd"] = 0

    for _ in range(100):

        result = execute_budgeted_openai_request(
            request,
            **settings,
        )

        assert result["cache_hit"]

        assert result["spending_summary"][
            "reported_cost_microusd"
        ] == 1000

    assert provider.call_count == 1


def test_cumulative_budget_enforced(settings):

    provider = MockOpenAI()

    execute_budgeted_openai_request(
        make_request(),
        provider,
        allow_generation=True,
        **settings,
    )

    second = make_request("Accretion physics")

    estimate = estimate_request_cost(
        second["payload"],
        "2",
        "10",
    )

    settings["budget_microusd"] = (
        estimate["reserved_cost_microusd"]
    )

    with pytest.raises(BudgetExceededError):

        execute_budgeted_openai_request(
            second,
            provider,
            allow_generation=True,
            **settings,
        )

    assert provider.call_count == 1


def test_incomplete_response_usage_preserved(settings):

    provider = MockOpenAI()

    provider.response["status"] = "incomplete"

    request = make_request()

    with pytest.raises(InvalidAIResponseError):

        execute_budgeted_openai_request(
            request,
            provider,
            allow_generation=True,
            **settings,
        )

    totals = get_spending_summary(
        settings["ledger_path"]
    )

    assert totals["reported_cost_microusd"] == 1000

    assert get_cache_summary(
        settings["cache_path"]
    )["response_count"] == 0

    with closing(
        sqlite3.connect(settings["ledger_path"])
    ) as conn:

        saved = conn.execute(
            "SELECT response_json FROM ai_generation_attempts"
        ).fetchone()[0]

    assert json.loads(saved)["status"] == "incomplete"

    with pytest.raises(PreviousAttemptError):

        execute_budgeted_openai_request(
            request,
            provider,
            allow_generation=True,
            **settings,
        )

    assert provider.call_count == 1


def test_unknown_usage_retains_reservation(settings):

    provider = MockOpenAI()

    provider.response["usage"] = None

    with pytest.raises(InvalidAIResponseError):

        execute_budgeted_openai_request(
            make_request(),
            provider,
            allow_generation=True,
            **settings,
        )

    totals = get_spending_summary(
        settings["ledger_path"]
    )

    assert totals["reserved_cost_microusd"] > 0

    assert totals["unresolved_attempt_count"] == 1


def test_connection_failure_not_automatically_repeated(
    settings,
):

    provider = MockOpenAI()

    def fail(model, payload):

        provider.call_count += 1

        raise TimeoutError("Simulated connection failure.")

    provider.generate = fail

    request = make_request()

    with pytest.raises(TimeoutError):

        execute_budgeted_openai_request(
            request,
            provider,
            allow_generation=True,
            **settings,
        )

    totals = get_spending_summary(
        settings["ledger_path"]
    )

    assert totals["unresolved_attempt_count"] == 1

    assert totals["reserved_cost_microusd"] > 0

    with pytest.raises(PreviousAttemptError):

        execute_budgeted_openai_request(
            request,
            provider,
            allow_generation=True,
            **settings,
        )

    assert provider.call_count == 1


def test_usage_above_reservation_not_hidden(settings):

    provider = MockOpenAI()

    provider.response["usage"]["input_tokens"] = 100000

    execute_budgeted_openai_request(
        make_request(),
        provider,
        allow_generation=True,
        **settings,
    )

    totals = get_spending_summary(
        settings["ledger_path"]
    )

    assert totals["reported_cost_microusd"] == 200800

    with pytest.raises(BudgetExceededError):

        execute_budgeted_openai_request(
            make_request("Another scientific concept"),
            provider,
            allow_generation=True,
            **settings,
        )

    assert provider.call_count == 1


def test_missing_prices_block_generation(settings):

    provider = MockOpenAI()

    settings["input_price_per_million"] = None

    with pytest.raises(ValueError):

        execute_budgeted_openai_request(
            make_request(),
            provider,
            allow_generation=True,
            **settings,
        )

    assert provider.call_count == 0

