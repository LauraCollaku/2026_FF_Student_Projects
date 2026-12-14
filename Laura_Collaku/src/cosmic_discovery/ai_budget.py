"""Persistent AI spending protection and token accounting."""

import sqlite3

from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING
from pathlib import Path

from .ai_cache import (
    DEFAULT_CACHE_PATH,
    canonical_json,
    prepare_request,
    request_fingerprint,
)

from .ai_provider import execute_ai_request

from .ai_openai import validate_openai_payload


BUDGET_VERSION = "1.0.0"

DEFAULT_LEDGER_PATH = (
    DEFAULT_CACHE_PATH.with_name("ai_spending.sqlite3")
)

INPUT_OVERHEAD_ALLOWANCE = 1024


# ============================================================
# FINANCIAL PROTECTION ERRORS
# ============================================================

class BudgetExceededError(RuntimeError):
    """The proposed request exceeds the configured budget."""


class PreviousAttemptError(RuntimeError):
    """An earlier generation attempt requires reconciliation."""


# ============================================================
# MONETARY CALCULATIONS
# ============================================================

def validate_price(value):

    if not isinstance(value, str):
        raise ValueError("Prices must be decimal strings.")

    price = Decimal(value)

    if not price.is_finite() or not 0 <= price <= 10000:
        raise ValueError("Invalid token price.")

    return price


def calculate_cost_microusd(
    input_tokens,
    output_tokens,
    input_price_per_million,
    output_price_per_million,
):

    for value in (input_tokens, output_tokens):

        if type(value) is not int or value < 0:
            raise ValueError("Invalid token count.")

    input_price = validate_price(input_price_per_million)

    output_price = validate_price(output_price_per_million)

    cost = (
        Decimal(input_tokens) * input_price
        + Decimal(output_tokens) * output_price
    )

    return int(
        cost.to_integral_value(rounding=ROUND_CEILING)
    )


def format_usd(microusd):

    return f"${Decimal(microusd) / Decimal(1000000):.6f}"


# ============================================================
# CONSERVATIVE PRE-GENERATION ESTIMATE
# ============================================================

def estimate_request_cost(
    payload,
    input_price_per_million,
    output_price_per_million,
):

    validate_openai_payload(payload)

    input_estimate = (
        len(payload["instructions"].encode("utf-8"))
        + len(payload["input"].encode("utf-8"))
        + INPUT_OVERHEAD_ALLOWANCE
    )

    output_limit = payload["max_output_tokens"]

    reserved_cost = calculate_cost_microusd(
        input_estimate,
        output_limit,
        input_price_per_million,
        output_price_per_million,
    )

    return {
        "estimated_input_tokens": input_estimate,
        "maximum_output_tokens": output_limit,
        "reserved_cost_microusd": reserved_cost,
        "estimate_is_guaranteed_upper_bound": False,
    }


# ============================================================
# PERSISTENT SPENDING LEDGER
# ============================================================

def initialize_spending_ledger(
    ledger_path=DEFAULT_LEDGER_PATH,
):

    path = Path(ledger_path)

    path.parent.mkdir(parents=True, exist_ok=True)

    with closing(sqlite3.connect(path, timeout=30)) as conn:

        with conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS ai_generation_attempts (

                    request_key TEXT PRIMARY KEY NOT NULL,

                    provider TEXT NOT NULL,

                    model TEXT NOT NULL,

                    status TEXT NOT NULL CHECK(
                        status IN (
                            'reserved',
                            'usage_reported',
                            'cost_uncertain'
                        )
                    ),

                    input_price_per_million TEXT NOT NULL,

                    output_price_per_million TEXT NOT NULL,

                    reserved_cost_microusd INTEGER NOT NULL
                        CHECK(reserved_cost_microusd >= 0),

                    reported_cost_microusd INTEGER,

                    input_tokens INTEGER,

                    output_tokens INTEGER,

                    response_json TEXT,

                    error_type TEXT,

                    created_at TEXT NOT NULL,

                    updated_at TEXT NOT NULL,

                    CHECK(length(request_key) = 64)

                )
            """)

    return path


def utc_now():

    return datetime.now(timezone.utc).isoformat()


def spending_totals(conn):

    row = conn.execute("""
        SELECT

            COUNT(*),

            COALESCE(SUM(
                CASE
                    WHEN status = 'usage_reported'
                    THEN reported_cost_microusd
                    ELSE 0
                END
            ), 0),

            COALESCE(SUM(
                CASE
                    WHEN status != 'usage_reported'
                    THEN reserved_cost_microusd
                    ELSE 0
                END
            ), 0),

            COALESCE(SUM(
                CASE
                    WHEN status != 'usage_reported'
                    THEN 1
                    ELSE 0
                END
            ), 0)

        FROM ai_generation_attempts
    """).fetchone()

    count, reported, reserved, unresolved = row

    return {
        "attempt_count": count,
        "reported_cost_microusd": reported,
        "reserved_cost_microusd": reserved,
        "committed_cost_microusd": reported + reserved,
        "unresolved_attempt_count": unresolved,
    }


def get_spending_summary(
    ledger_path=DEFAULT_LEDGER_PATH,
):

    path = Path(ledger_path)

    if not path.exists():

        return {
            "attempt_count": 0,
            "reported_cost_microusd": 0,
            "reserved_cost_microusd": 0,
            "committed_cost_microusd": 0,
            "unresolved_attempt_count": 0,
        }

    with closing(sqlite3.connect(path, timeout=30)) as conn:

        conn.execute("PRAGMA query_only = ON")

        return spending_totals(conn)


# ============================================================
# RESERVE MONEY BEFORE CONTACTING OPENAI
# ============================================================

def reserve_generation(
    request,
    estimate,
    *,
    budget_microusd,
    input_price_per_million,
    output_price_per_million,
    ledger_path,
):

    if (
        type(budget_microusd) is not int
        or not 0 <= budget_microusd <= 10**12
    ):

        raise ValueError("Invalid spending budget.")

    path = initialize_spending_ledger(ledger_path)

    key = request_fingerprint(request)

    reservation = estimate["reserved_cost_microusd"]

    now = utc_now()

    with closing(sqlite3.connect(path, timeout=30)) as conn:

        with conn:

            conn.execute("BEGIN IMMEDIATE")

            previous = conn.execute(
                """
                SELECT status
                FROM ai_generation_attempts
                WHERE request_key = ?
                """,
                (key,),
            ).fetchone()

            if previous is not None:

                raise PreviousAttemptError(
                    "A previous generation attempt exists. "
                    "Inspect the spending ledger before retrying."
                )

            totals = spending_totals(conn)

            projected = (
                totals["committed_cost_microusd"]
                + reservation
            )

            if projected > budget_microusd:

                raise BudgetExceededError(
                    f"Projected spending {format_usd(projected)} "
                    f"exceeds budget {format_usd(budget_microusd)}."
                )

            conn.execute(
                """
                INSERT INTO ai_generation_attempts (

                    request_key,
                    provider,
                    model,
                    status,
                    input_price_per_million,
                    output_price_per_million,
                    reserved_cost_microusd,
                    created_at,
                    updated_at

                )

                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    key,
                    request["provider"],
                    request["model"],
                    "reserved",
                    input_price_per_million,
                    output_price_per_million,
                    reservation,
                    now,
                    now,
                ),
            )

    return key


# ============================================================
# RECORD REPORTED USAGE OR UNCERTAIN COST
# ============================================================

def record_attempt_result(
    key,
    *,
    response=None,
    error_type=None,
    ledger_path,
):

    with closing(
        sqlite3.connect(ledger_path, timeout=30)
    ) as conn:

        with conn:

            conn.execute("BEGIN IMMEDIATE")

            row = conn.execute(
                """
                SELECT
                    status,
                    input_price_per_million,
                    output_price_per_million
                FROM ai_generation_attempts
                WHERE request_key = ?
                """,
                (key,),
            ).fetchone()

            if row is None or row[0] != "reserved":

                raise RuntimeError(
                    "Missing or finalized spending reservation."
                )

            status = "cost_uncertain"

            input_tokens = None
            output_tokens = None
            cost = None

            response_json = (
                canonical_json(response)
                if response is not None
                else None
            )

            usage = (
                response.get("usage")
                if isinstance(response, dict)
                else None
            )

            if isinstance(usage, dict):

                incoming = usage.get("input_tokens")

                outgoing = usage.get("output_tokens")

                if (
                    type(incoming) is int
                    and type(outgoing) is int
                    and incoming >= 0
                    and outgoing >= 0
                ):

                    input_tokens = incoming
                    output_tokens = outgoing

                    cost = calculate_cost_microusd(
                        incoming,
                        outgoing,
                        row[1],
                        row[2],
                    )

                    status = "usage_reported"

            conn.execute(
                """
                UPDATE ai_generation_attempts

                SET
                    status = ?,
                    reported_cost_microusd = ?,
                    input_tokens = ?,
                    output_tokens = ?,
                    response_json = ?,
                    error_type = ?,
                    updated_at = ?

                WHERE request_key = ?
                """,
                (
                    status,
                    cost,
                    input_tokens,
                    output_tokens,
                    response_json,
                    error_type,
                    utc_now(),
                    key,
                ),
            )


# ============================================================
# BUDGET-CONTROLLED OPENAI PROVIDER
# ============================================================

class BudgetControlledProvider:

    name = "openai"

    def __init__(
        self,
        provider,
        *,
        budget_microusd,
        input_price_per_million,
        output_price_per_million,
        ledger_path,
    ):

        if provider.name != self.name:
            raise ValueError("Expected an OpenAI provider.")

        self._provider = provider

        self._budget = budget_microusd

        self._input_price = input_price_per_million

        self._output_price = output_price_per_million

        self._ledger_path = Path(ledger_path).resolve()

    def generate(self, model, payload):

        request = prepare_request(
            self.name,
            model,
            payload,
        )

        estimate = estimate_request_cost(
            payload,
            self._input_price,
            self._output_price,
        )

        key = reserve_generation(
            request,
            estimate,
            budget_microusd=self._budget,
            input_price_per_million=self._input_price,
            output_price_per_million=self._output_price,
            ledger_path=self._ledger_path,
        )

        try:

            response = self._provider.generate(
                model,
                payload,
            )

        except Exception as error:

            # The provider might have processed the request.
            # Do not assume a failed connection was free.

            record_attempt_result(
                key,
                error_type=type(error).__name__,
                ledger_path=self._ledger_path,
            )

            raise

        # Record usage and response BEFORE the ordinary
        # execution engine validates or caches the answer.
        # This includes incomplete responses and refusals.

        record_attempt_result(
            key,
            response=response,
            ledger_path=self._ledger_path,
        )

        return response


# ============================================================
# PUBLIC CACHE-FIRST BUDGET-CONTROLLED EXECUTION
# ============================================================

def execute_budgeted_openai_request(
    request,
    provider=None,
    *,
    allow_generation=False,
    budget_microusd=0,
    input_price_per_million=None,
    output_price_per_million=None,
    cache_path=DEFAULT_CACHE_PATH,
    ledger_path=DEFAULT_LEDGER_PATH,
):

    if request.get("provider") != "openai":

        raise ValueError("Expected an OpenAI request.")

    if Path(cache_path).resolve() == Path(ledger_path).resolve():

        raise ValueError("Cache and ledger must be separate.")

    controlled = None

    if provider is not None:

        controlled = BudgetControlledProvider(
            provider,
            budget_microusd=budget_microusd,
            input_price_per_million=input_price_per_million,
            output_price_per_million=output_price_per_million,
            ledger_path=ledger_path,
        )

    result = execute_ai_request(
        request,
        controlled,
        allow_generation=allow_generation,
        cache_path=cache_path,
    )

    return {
        **result,
        "budget_version": BUDGET_VERSION,
        "spending_summary": get_spending_summary(
            ledger_path
        ),
    }

