"""Offline regression tests for the scientific AI tutor."""

import json

import pytest

from src.cosmic_discovery import ai_tutor

from src.cosmic_discovery.ai_cache import (
    request_fingerprint,
)

from src.cosmic_discovery.ai_budget import (
    execute_budgeted_openai_request,
)

from src.cosmic_discovery.ai_provider import (
    GenerationNotAuthorizedError,
)


@pytest.fixture
def scientific_context(monkeypatch):

    context = {
        "context_version": "1.1.0",
        "entity": {
            "object_id": 3,
            "canonical_name": "Cygnus X-1",
            "object_type": "High-mass X-ray binary",
        },
        "classification_claims": [
            {
                "claim_id": 6,
                "scientific_status": "supported",
                "classification_name": "X-ray binary",
                "evidence": [
                    {
                        "evidence_id": 13,
                        "claim_id": 6,
                        "source_name": "Simulated source",
                        "evidence_role": "supporting",
                    }
                ],
            }
        ],
        "measurements": [],
        "relationships": [],
    }

    monkeypatch.setattr(
        ai_tutor,
        "build_scientific_context",
        lambda *args, **kwargs: context,
    )

    return context


def make_request(question="Explain Cygnus X-1."):

    return ai_tutor.prepare_tutor_request(
        "Cygnus X-1",
        question,
        model="offline-test-model",
        max_output_tokens=1024,
    )


class MockTutorProvider:

    name = "openai"

    def __init__(self):

        self.call_count = 0

    def generate(self, model, payload):

        self.call_count += 1

        return {
            "status": "completed",
            "text": "Cygnus X-1 is an X-ray binary.",
            "usage": {
                "input_tokens": 500,
                "output_tokens": 100,
            },
        }


@pytest.fixture
def settings(tmp_path):

    return {
        "cache_path": tmp_path / "cache.sqlite3",
        "ledger_path": tmp_path / "spending.sqlite3",
        "budget_microusd": 100000,
        "input_price_per_million": "2",
        "output_price_per_million": "10",
    }


def test_tutor_request_construction(scientific_context):

    request = make_request()

    assert request["provider"] == "openai"
    assert request["model"] == "offline-test-model"
    assert request["payload"]["max_output_tokens"] == 1024


def test_scientific_context_preserved(scientific_context):

    request = make_request()

    payload = json.loads(request["payload"]["input"])

    assert payload["scientific_context"] == scientific_context


def test_question_preserved(scientific_context):

    question = "What produces the X-ray emission?"

    request = make_request(question)

    payload = json.loads(request["payload"]["input"])

    assert payload["question"] == question


def test_scientific_evidence_preserved(scientific_context):

    request = make_request()

    payload = json.loads(request["payload"]["input"])

    evidence = payload["scientific_context"][
        "classification_claims"
    ][0]["evidence"][0]

    assert evidence["evidence_id"] == 13
    assert evidence["evidence_role"] == "supporting"


def test_identical_questions_have_same_identity(
    scientific_context,
):

    assert (
        request_fingerprint(make_request())
        == request_fingerprint(make_request())
    )


def test_different_questions_have_different_identity(
    scientific_context,
):

    first = make_request("Explain X-ray emission.")
    second = make_request("Explain gravitational collapse.")

    assert (
        request_fingerprint(first)
        != request_fingerprint(second)
    )


@pytest.mark.parametrize(
    "question",
    ["", " ", None, 123, "x" * 2001],
)
def test_invalid_questions_rejected(question):

    with pytest.raises(ValueError):

        make_request(question)


def test_unauthorized_tutoring_blocked(
    scientific_context,
    settings,
):

    provider = MockTutorProvider()

    with pytest.raises(GenerationNotAuthorizedError):

        execute_budgeted_openai_request(
            make_request(),
            provider,
            **settings,
        )

    assert provider.call_count == 0


def test_budget_controlled_tutoring(
    scientific_context,
    settings,
):

    provider = MockTutorProvider()

    result = execute_budgeted_openai_request(
        make_request(),
        provider,
        allow_generation=True,
        **settings,
    )

    assert provider.call_count == 1

    assert result["spending_summary"][
        "attempt_count"
    ] == 1

    assert result["spending_summary"][
        "reported_cost_microusd"
    ] == 2000


def test_offline_tutor_cache(
    scientific_context,
    settings,
):

    provider = MockTutorProvider()
    request = make_request()

    first = execute_budgeted_openai_request(
        request,
        provider,
        allow_generation=True,
        **settings,
    )

    cached = execute_budgeted_openai_request(
        request,
        provider=None,
        allow_generation=False,
        **settings,
    )

    assert provider.call_count == 1

    assert (
        first["spending_summary"]
        == cached["spending_summary"]
    )
