"""Regression and transactional tests for the research registry."""

import sqlite3

import pytest

from src.cosmic_discovery.database import get_connection

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.research_catalogue import (
    get_research_catalogue_summary,
)

from src.cosmic_discovery.research_initializer import (
    ResearchRegistryError,
    build_expected_registry,
    read_registry,
    initialize_research_registry,
    validate_research_registry,
)


REGISTRY_TABLES = (
    "research_domains",
    "research_topics",
    "research_topic_domains",
    "research_topic_keywords",
)


# ============================================================
# DATABASE FIXTURES
# ============================================================


@pytest.fixture
def research_database(scientific_database):

    apply_migrations(
        scientific_database,
        target_version="043"
    )

    return scientific_database


@pytest.fixture
def initialized_research_database(research_database):

    initialize_research_registry(
        research_database
    )

    return research_database


# ============================================================
# INSPECTION HELPERS
# ============================================================


def get_registry_counts(database_path):

    with get_connection(database_path) as connection:

        return {

            table: connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            for table in REGISTRY_TABLES

        }


def get_registry_snapshot(database_path):

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        return {

            table: sorted(
                tuple(row)
                for row in connection.execute(
                    f"SELECT * FROM {table}"
                )
            )

            for table in REGISTRY_TABLES

        }


# ============================================================
# INITIALIZATION TESTS
# ============================================================


def test_empty_registry(research_database):

    counts = get_registry_counts(
        research_database
    )

    assert all(
        count == 0
        for count in counts.values()
    )


def test_successful_initialization(research_database):

    result = initialize_research_registry(
        research_database
    )

    summary = get_research_catalogue_summary()

    assert result["status"] == "initialized"

    assert result["catalogue_version"] == (
        summary["version"]
    )

    assert result["domains"] == (
        summary["domain_count"]
    )

    assert result["topics"] == (
        summary["topic_count"]
    )

    assert result["connections"] == (
        summary["domain_connection_count"]
    )

    assert result["keywords"] == (
        summary["keyword_count"]
    )


def test_exact_catalogue_agreement(
    initialized_research_database
):

    expected = build_expected_registry()

    with get_connection(
        initialized_research_database
    ) as connection:

        actual = read_registry(connection)

    assert actual == expected


def test_repeated_initialization(
    initialized_research_database
):

    before = get_registry_snapshot(
        initialized_research_database
    )

    for _ in range(3):

        result = initialize_research_registry(
            initialized_research_database
        )

        assert result["status"] == (
            "already_initialized"
        )

    after = get_registry_snapshot(
        initialized_research_database
    )

    assert before == after


def test_validation_is_read_only(
    initialized_research_database
):

    before = get_registry_snapshot(
        initialized_research_database
    )

    result = validate_research_registry(
        initialized_research_database
    )

    assert result["valid"] is True

    after = get_registry_snapshot(
        initialized_research_database
    )

    assert before == after


def test_missing_migration_rejected(
    scientific_database
):

    with pytest.raises(
        ResearchRegistryError,
        match="Migration 043"
    ):

        initialize_research_registry(
            scientific_database
        )


def test_empty_registry_validation_rejected(
    research_database
):

    with pytest.raises(
        ResearchRegistryError,
        match="Registry mismatch"
    ):

        validate_research_registry(
            research_database
        )

    assert all(
        count == 0
        for count in get_registry_counts(
            research_database
        ).values()
    )


# ============================================================
# PARTIAL REGISTRY PROTECTION
# ============================================================


def test_partial_registry_rejected(
    research_database
):

    with get_connection(
        research_database
    ) as connection:

        connection.execute(
            """
            INSERT INTO research_domains (
                domain_key,
                domain_name,
                description
            )
            VALUES (?, ?, ?)
            """,
            (
                "synthetic_domain",
                "Synthetic domain",
                "An incomplete registry test record."
            )
        )

    before = get_registry_snapshot(
        research_database
    )

    with pytest.raises(
        ResearchRegistryError,
        match="Registry mismatch"
    ):

        initialize_research_registry(
            research_database
        )

    after = get_registry_snapshot(
        research_database
    )

    assert before == after


# ============================================================
# REGISTRY DRIFT DETECTION
# ============================================================


@pytest.mark.parametrize(
    "statement",
    [

        """
        UPDATE research_domains
        SET description = 'Modified scientific description'
        WHERE domain_key = 'general_relativity'
        """,

        """
        UPDATE research_topics
        SET description = 'Modified scientific topic'
        WHERE topic_key = 'kerr_spacetime'
        """,

        """
        DELETE FROM research_topic_keywords
        WHERE keyword_id = (
            SELECT MIN(keyword_id)
            FROM research_topic_keywords
        )
        """,

        """
        DELETE FROM research_topic_domains
        WHERE rowid = (
            SELECT MIN(rowid)
            FROM research_topic_domains
        )
        """,

        """
        INSERT INTO research_topics (
            topic_key,
            topic_name,
            description
        )
        VALUES (
            'unexpected_topic',
            'Unexpected research topic',
            'A synthetic unexpected scientific record.'
        )
        """,

    ]
)
def test_registry_drift_detected(
    initialized_research_database,
    statement
):

    with get_connection(
        initialized_research_database
    ) as connection:

        cursor = connection.execute(statement)

        assert cursor.rowcount == 1

    before = get_registry_snapshot(
        initialized_research_database
    )

    with pytest.raises(
        ResearchRegistryError,
        match="Registry mismatch"
    ):

        validate_research_registry(
            initialized_research_database
        )

    with pytest.raises(
        ResearchRegistryError,
        match="Registry mismatch"
    ):

        initialize_research_registry(
            initialized_research_database
        )

    after = get_registry_snapshot(
        initialized_research_database
    )

    assert before == after


# ============================================================
# ATOMIC TRANSACTION PROTECTION
# ============================================================


@pytest.mark.parametrize(
    "failure_table",
    REGISTRY_TABLES
)
def test_initialization_failure_rolls_back(
    research_database,
    failure_table
):

    with get_connection(
        research_database
    ) as connection:

        connection.execute(
            f"""
            CREATE TRIGGER synthetic_registry_failure

            BEFORE INSERT ON {failure_table}

            BEGIN

                SELECT RAISE(
                    ABORT,
                    'Synthetic registry initialization failure'
                );

            END
            """
        )

    before = get_registry_snapshot(
        research_database
    )

    with pytest.raises(
        sqlite3.IntegrityError,
        match="Synthetic registry initialization failure"
    ):

        initialize_research_registry(
            research_database
        )

    after = get_registry_snapshot(
        research_database
    )

    assert before == after

    assert all(
        count == 0
        for count in get_registry_counts(
            research_database
        ).values()
    )

    # Remove the simulated failure and verify recovery.

    with get_connection(
        research_database
    ) as connection:

        connection.execute(
            "DROP TRIGGER synthetic_registry_failure"
        )

    result = initialize_research_registry(
        research_database
    )

    assert result["status"] == "initialized"

    assert validate_research_registry(
        research_database
    )["valid"] is True


# ============================================================
# DATABASE CONSTRAINT TESTS
# ============================================================


def test_duplicate_topic_key_rejected(
    initialized_research_database
):

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(
            initialized_research_database
        ) as connection:

            connection.execute(
                """
                INSERT INTO research_topics (
                    topic_key,
                    topic_name,
                    description
                )
                VALUES (?, ?, ?)
                """,
                (
                    "kerr_spacetime",
                    "Duplicate synthetic topic",
                    "A duplicate identifier test."
                )
            )


def test_duplicate_domain_key_rejected(
    initialized_research_database
):

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(
            initialized_research_database
        ) as connection:

            connection.execute(
                """
                INSERT INTO research_domains (
                    domain_key,
                    domain_name,
                    description
                )
                VALUES (?, ?, ?)
                """,
                (
                    "general_relativity",
                    "Duplicate synthetic domain",
                    "A duplicate domain identifier test."
                )
            )


def test_unknown_topic_reference_rejected(
    initialized_research_database
):

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(
            initialized_research_database
        ) as connection:

            connection.execute(
                """
                INSERT INTO research_topic_keywords (
                    topic_id,
                    keyword
                )
                VALUES (?, ?)
                """,
                (
                    -999999,
                    "invalid topic reference"
                )
            )


def test_duplicate_keyword_rejected(
    initialized_research_database
):

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(
            initialized_research_database
        ) as connection:

            existing = connection.execute(
                """
                SELECT topic_id, keyword
                FROM research_topic_keywords
                ORDER BY keyword_id
                LIMIT 1
                """
            ).fetchone()

            connection.execute(
                """
                INSERT INTO research_topic_keywords (
                    topic_id,
                    keyword
                )
                VALUES (?, ?)
                """,
                (
                    existing["topic_id"],
                    existing["keyword"].upper()
                )
            )


def test_final_database_integrity(
    initialized_research_database
):

    with get_connection(
        initialized_research_database
    ) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        assert connection.execute(
            "SELECT MAX(version) FROM schema_migrations"
        ).fetchone()[0] == "043"

