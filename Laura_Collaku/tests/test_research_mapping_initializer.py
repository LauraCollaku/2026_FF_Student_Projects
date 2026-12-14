"""Regression tests for transactional scientific mapping initialization."""

import sqlite3

from pathlib import Path

import pytest

from src.cosmic_discovery.database import get_connection

from src.cosmic_discovery.research_mappings import (
    VALID_CLASSIFICATIONS,
    CLASSIFICATION_RESEARCH_MAPPINGS,
    get_research_mapping_summary,
)

from src.cosmic_discovery.research_initializer import (
    initialize_research_registry,
)

from src.cosmic_discovery.research_mapping_initializer import (
    ResearchMappingRegistryError,
    build_expected_mapping_registry,
    read_mapping_registry,
    initialize_research_mappings,
    validate_research_mappings,
)


MIGRATIONS = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "cosmic_discovery"
    / "migrations"
)


# ============================================================
# ISOLATED TEST DATABASE
# ============================================================


@pytest.fixture
def mapping_database(tmp_path):

    database = tmp_path / "research_mapping_test.db"

    with get_connection(database) as connection:

        connection.executescript(
            """
            CREATE TABLE schema_migrations (
                version TEXT PRIMARY KEY,
                description TEXT NOT NULL,
                applied_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE classifications (
                classification_id INTEGER PRIMARY KEY,
                classification_name TEXT NOT NULL UNIQUE,
                classification_group TEXT NOT NULL,
                description TEXT,
                classification_dimension TEXT
            );
            """
        )

        connection.executemany(
            """
            INSERT INTO classifications (
                classification_name,
                classification_group
            )
            VALUES (?, ?)
            """,
            [
                (name, "Test taxonomy")
                for name in sorted(VALID_CLASSIFICATIONS)
            ]
        )

        for version in ("043", "044"):

            files = list(
                MIGRATIONS.glob(f"{version}_*.sql")
            )

            assert len(files) == 1

            connection.executescript(
                files[0].read_text(encoding="utf-8")
            )

    initialize_research_registry(database)

    return database


@pytest.fixture
def initialized_mapping_database(mapping_database):

    initialize_research_mappings(mapping_database)

    return mapping_database


def mapping_count(database):

    with get_connection(database) as connection:

        return connection.execute(
            """
            SELECT COUNT(*)
            FROM classification_research_topics
            """
        ).fetchone()[0]


def mapping_snapshot(database):

    with get_connection(database) as connection:

        return [
            tuple(row)
            for row in connection.execute(
                """
                SELECT *
                FROM classification_research_topics
                ORDER BY classification_id, topic_id
                """
            )
        ]


# ============================================================
# COMPLETE REGISTRY INITIALIZATION
# ============================================================


def test_expected_mapping_registry():

    expected = build_expected_mapping_registry()

    assert len(expected) == 815

    assert len({
        record[0]
        for record in expected
    }) == 164

    assert len({
        record[1]
        for record in expected
    }) == 291

    assert sum(
        record[2] == "include"
        for record in expected
    ) == 814

    assert sum(
        record[2] == "exclude"
        for record in expected
    ) == 1


def test_complete_initialization(mapping_database):

    result = initialize_research_mappings(
        mapping_database
    )

    assert result["status"] == "initialized"
    assert result["catalogue_version"] == "1.0.0"

    assert result["mapping_count"] == 815
    assert result["classification_count"] == 164
    assert result["topic_count"] == 291

    assert result["inclusion_count"] == 814
    assert result["exclusion_count"] == 1

    assert mapping_count(mapping_database) == 815

    with get_connection(mapping_database) as connection:

        assert read_mapping_registry(connection) == (
            build_expected_mapping_registry()
        )


def test_idempotent_initialization(
    initialized_mapping_database
):

    database = initialized_mapping_database

    before = mapping_snapshot(database)

    for _ in range(3):

        result = initialize_research_mappings(database)

        assert result["status"] == "already_initialized"

    assert mapping_snapshot(database) == before


def test_read_only_validation(
    initialized_mapping_database
):

    database = initialized_mapping_database

    before = mapping_snapshot(database)

    result = validate_research_mappings(database)

    assert result["valid"] is True
    assert result["mapping_count"] == 815

    assert mapping_snapshot(database) == before


def test_empty_registry_validation_rejected(
    mapping_database
):

    with pytest.raises(ResearchMappingRegistryError):

        validate_research_mappings(mapping_database)

    assert mapping_count(mapping_database) == 0


# ============================================================
# REQUIRED SCHEMA AND REFERENCES
# ============================================================


@pytest.mark.parametrize("version", ["043", "044"])
def test_missing_required_migration(
    mapping_database,
    version
):

    with get_connection(mapping_database) as connection:

        connection.execute(
            """
            DELETE FROM schema_migrations
            WHERE version = ?
            """,
            (version,)
        )

    with pytest.raises(
        ResearchMappingRegistryError,
        match="Missing required migrations"
    ):

        initialize_research_mappings(mapping_database)

    assert mapping_count(mapping_database) == 0


def test_missing_classification_reference(
    mapping_database
):

    with get_connection(mapping_database) as connection:

        connection.execute(
            """
            DELETE FROM classifications
            WHERE classification_name = 'Black hole'
            """
        )

    with pytest.raises(
        ResearchMappingRegistryError,
        match="Missing classification references"
    ):

        initialize_research_mappings(mapping_database)

    assert mapping_count(mapping_database) == 0


def test_missing_topic_reference(mapping_database):

    with get_connection(mapping_database) as connection:

        connection.execute(
            """
            UPDATE research_topics
            SET topic_key = 'synthetic_changed_topic'
            WHERE topic_key = 'event_horizons'
            """
        )

    with pytest.raises(
        ResearchMappingRegistryError,
        match="Missing research topic references"
    ):

        initialize_research_mappings(mapping_database)

    assert mapping_count(mapping_database) == 0


# ============================================================
# TRANSACTIONAL ROLLBACK
# ============================================================


@pytest.mark.parametrize(
    "failure_after",
    [0, 1, 100, 814]
)
def test_initialization_failure_rolls_back(
    mapping_database,
    failure_after
):

    with get_connection(mapping_database) as connection:

        connection.execute(
            f"""
            CREATE TRIGGER synthetic_mapping_failure

            BEFORE INSERT
            ON classification_research_topics

            WHEN (
                SELECT COUNT(*)
                FROM classification_research_topics
            ) >= {failure_after}

            BEGIN

                SELECT RAISE(
                    ABORT,
                    'Synthetic mapping failure'
                );

            END
            """
        )

    with pytest.raises(
        sqlite3.IntegrityError,
        match="Synthetic mapping failure"
    ):

        initialize_research_mappings(mapping_database)

    assert mapping_count(mapping_database) == 0

    with get_connection(mapping_database) as connection:

        connection.execute(
            "DROP TRIGGER synthetic_mapping_failure"
        )

    result = initialize_research_mappings(
        mapping_database
    )

    assert result["status"] == "initialized"
    assert mapping_count(mapping_database) == 815


# ============================================================
# SCIENTIFIC MAPPING DRIFT DETECTION
# ============================================================


BLACK_HOLE_MAPPING = """
    WHERE classification_id = (
        SELECT classification_id
        FROM classifications
        WHERE classification_name = 'Black hole'
    )

    AND topic_id = (
        SELECT topic_id
        FROM research_topics
        WHERE topic_key = 'event_horizons'
    )
"""


@pytest.mark.parametrize(
    "modification",
    [
        "mapping_action = 'exclude'",
        "applies_to_descendants = 0",
        "scientific_rationale = 'Synthetic alteration'",
    ]
)
def test_modified_mapping_detected(
    initialized_mapping_database,
    modification
):

    database = initialized_mapping_database

    with get_connection(database) as connection:

        connection.execute(
            f"""
            UPDATE classification_research_topics
            SET {modification}
            """
            + BLACK_HOLE_MAPPING
        )

    modified = mapping_snapshot(database)

    for function in (
        initialize_research_mappings,
        validate_research_mappings,
    ):

        with pytest.raises(
            ResearchMappingRegistryError,
            match="Modified mappings: 1"
        ):

            function(database)

    assert mapping_snapshot(database) == modified


def test_missing_mapping_detected(
    initialized_mapping_database
):

    database = initialized_mapping_database

    with get_connection(database) as connection:

        connection.execute(
            """
            DELETE FROM classification_research_topics
            """
            + BLACK_HOLE_MAPPING
        )

    assert mapping_count(database) == 814

    for function in (
        initialize_research_mappings,
        validate_research_mappings,
    ):

        with pytest.raises(
            ResearchMappingRegistryError,
            match="Missing mappings: 1"
        ):

            function(database)

    assert mapping_count(database) == 814


def test_unexpected_mapping_detected(
    initialized_mapping_database
):

    database = initialized_mapping_database

    unused_topic = get_research_mapping_summary()[
        "unused_topics"
    ][0]

    with get_connection(database) as connection:

        connection.execute(
            """
            INSERT INTO classification_research_topics (
                classification_id,
                topic_id,
                mapping_action,
                applies_to_descendants,
                scientific_rationale
            )
            VALUES (
                (
                    SELECT classification_id
                    FROM classifications
                    WHERE classification_name = 'Black hole'
                ),
                (
                    SELECT topic_id
                    FROM research_topics
                    WHERE topic_key = ?
                ),
                'include',
                1,
                'Unexpected synthetic mapping'
            )
            """,
            (unused_topic,)
        )

    assert mapping_count(database) == 816

    for function in (
        initialize_research_mappings,
        validate_research_mappings,
    ):

        with pytest.raises(
            ResearchMappingRegistryError,
            match="Unexpected mappings: 1"
        ):

            function(database)

    assert mapping_count(database) == 816


# ============================================================
# SCIENTIFIC RULE PRESERVATION
# ============================================================


def test_exclusion_preserved(
    initialized_mapping_database
):

    with get_connection(
        initialized_mapping_database
    ) as connection:

        records = read_mapping_registry(connection)

    expected = next(

        ("Black hole", *rule)

        for rule in
        CLASSIFICATION_RESEARCH_MAPPINGS["Black hole"]

        if rule[0] == "equations_of_state"

    )

    assert expected in records
    assert expected[2] == "exclude"


def test_non_inheritable_mapping_preserved(
    initialized_mapping_database
):

    with get_connection(
        initialized_mapping_database
    ) as connection:

        records = read_mapping_registry(connection)

    expected = next(

        ("Primordial black hole", *rule)

        for rule in CLASSIFICATION_RESEARCH_MAPPINGS[
            "Primordial black hole"
        ]

        if rule[0] == "dark_matter_candidates"

    )

    assert expected in records
    assert expected[3] == 0


# ============================================================
# DATABASE CONSTRAINTS AND INTEGRITY
# ============================================================


def test_duplicate_mapping_rejected(
    initialized_mapping_database
):

    with get_connection(
        initialized_mapping_database
    ) as connection:

        with pytest.raises(sqlite3.IntegrityError):

            connection.execute(
                """
                INSERT INTO classification_research_topics (
                    classification_id,
                    topic_id,
                    mapping_action,
                    applies_to_descendants,
                    scientific_rationale
                )

                SELECT
                    classification_id,
                    topic_id,
                    mapping_action,
                    applies_to_descendants,
                    scientific_rationale

                FROM classification_research_topics

                LIMIT 1
                """
            )


def test_database_integrity(
    initialized_mapping_database
):

    with get_connection(
        initialized_mapping_database
    ) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        assert connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0] == 1

