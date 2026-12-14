"""Database-level scientific retrieval integrity tests."""

import json
import sqlite3

from pathlib import Path

import pytest


MIGRATIONS = (
    Path(__file__).resolve().parents[1]
    / "src/cosmic_discovery/migrations"
)


@pytest.fixture
def database():

    connection = sqlite3.connect(":memory:")

    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA recursive_triggers = ON")

    connection.executescript("""
        CREATE TABLE schema_migrations (
            version TEXT PRIMARY KEY,
            description TEXT NOT NULL
        );

        CREATE TABLE astronomical_objects (
            object_id INTEGER PRIMARY KEY
        );

        CREATE TABLE scientific_publications (
            publication_id INTEGER PRIMARY KEY
        );

        CREATE TABLE publication_identifiers (
            publication_id INTEGER NOT NULL,
            identifier_type TEXT NOT NULL,
            identifier_value TEXT NOT NULL
        );

        CREATE TABLE research_topics (
            topic_id INTEGER PRIMARY KEY
        );

        INSERT INTO astronomical_objects VALUES (1);

        INSERT INTO scientific_publications VALUES (1);
        INSERT INTO scientific_publications VALUES (2);

        INSERT INTO publication_identifiers
        VALUES (1, 'arxiv', '2501.00001');

        INSERT INTO publication_identifiers
        VALUES (2, 'arxiv', '2501.00002');

        INSERT INTO research_topics VALUES (1);
    """)

    for version in ("045", "046"):

        paths = list(
            MIGRATIONS.glob(f"{version}_*.sql")
        )

        assert len(paths) == 1

        connection.executescript(
            paths[0].read_text(encoding="utf-8")
        )

    connection.execute("""
        INSERT INTO specialized_literature_searches (
            search_id,
            object_id,
            provider,
            query_key,
            search_query,
            retrieval_fingerprint,
            requested_limit,
            result_count,
            retrieved_at,
            search_metadata
        )
        VALUES (
            1, 1, 'arxiv', ?, 'synthetic query',
            ?, 5, 3,
            '2026-11-28T20:00:00+00:00',
            '{}'
        )
    """, ("a" * 64, "b" * 64))

    raw_metadata = json.dumps({
        "arxiv_id": "2501.00001",
        "versioned_arxiv_id": "2501.00001v1",
    })

    connection.execute("""
        INSERT INTO specialized_literature_results (
            result_id,
            search_id,
            result_position,
            publication_id,
            provider_identifier,
            versioned_identifier,
            raw_metadata
        )
        VALUES (
            1, 1, 1, 1,
            '2501.00001',
            '2501.00001v1',
            ?
        )
    """, (raw_metadata,))

    connection.execute("""
        INSERT INTO specialized_literature_screenings (
            screening_id,
            result_id,
            topic_id,
            strategy_key,
            screening_version,
            research_scope,
            screening_status,
            strategy_snapshot,
            assessment
        )
        VALUES (
            1, 1, 1,
            'synthetic_strategy',
            '1.0.0',
            'entity_specific',
            'complete_lexical_match',
            '{}',
            '{}'
        )
    """)

    connection.commit()

    try:

        yield connection

    finally:

        connection.close()


TABLES = (
    ("specialized_literature_searches", "search_id"),
    ("specialized_literature_results", "result_id"),
    ("specialized_literature_screenings", "screening_id"),
)


@pytest.mark.parametrize("table,key", TABLES)
@pytest.mark.parametrize("operation", ["update", "delete"])
def test_immutable_records(database, table, key, operation):

    before = database.execute(
        f"SELECT * FROM {table}"
    ).fetchall()

    if operation == "update":

        statement = f"UPDATE {table} SET {key} = {key}"

    else:

        statement = f"DELETE FROM {table}"

    with pytest.raises(
        sqlite3.IntegrityError,
        match="immutable"
    ):

        database.execute(statement)

    assert database.execute(
        f"SELECT * FROM {table}"
    ).fetchall() == before


@pytest.mark.parametrize("table,key", TABLES)
@pytest.mark.parametrize("recursive_triggers", [0, 1])
def test_replacement_protection(
    database,
    table,
    key,
    recursive_triggers
):

    database.execute(
        f"PRAGMA recursive_triggers = {recursive_triggers}"
    )

    before = database.execute(
        f"SELECT * FROM {table}"
    ).fetchall()

    with pytest.raises(sqlite3.IntegrityError):

        database.execute(f"""
            INSERT OR REPLACE INTO {table}
            SELECT * FROM {table}
        """)

    assert database.execute(
        f"SELECT * FROM {table}"
    ).fetchall() == before


@pytest.mark.parametrize("table,key", TABLES)
def test_natural_identity_replacement(database, table, key):

    columns = [
        row[1]
        for row in database.execute(
            f"PRAGMA table_info({table})"
        )
        if row[1] != key
    ]

    names = ", ".join(columns)

    with pytest.raises(sqlite3.IntegrityError):

        database.execute(f"""
            INSERT OR REPLACE INTO {table} ({names})
            SELECT {names} FROM {table}
        """)


def insert_result(
    database,
    position=2,
    publication_id=1,
    identifier="2501.00001",
    versioned_identifier="2501.00001v1",
    metadata=None
):

    if metadata is None:

        metadata = {
            "arxiv_id": identifier,
            "versioned_arxiv_id": versioned_identifier,
        }

    database.execute("""
        INSERT INTO specialized_literature_results (
            search_id,
            result_position,
            publication_id,
            provider_identifier,
            versioned_identifier,
            raw_metadata
        )
        VALUES (1, ?, ?, ?, ?, ?)
    """, (
        position,
        publication_id,
        identifier,
        versioned_identifier,
        json.dumps(metadata),
    ))


def test_invalid_result_position(database):

    with pytest.raises(
        sqlite3.IntegrityError,
        match="position"
    ):

        insert_result(
            database,
            position=4
        )


def test_publication_identity_mismatch(database):

    with pytest.raises(
        sqlite3.IntegrityError,
        match="identifier"
    ):

        insert_result(
            database,
            publication_id=2
        )


@pytest.mark.parametrize(
    "metadata",
    [
        {},
        {
            "arxiv_id": "2501.00002",
            "versioned_arxiv_id": "2501.00001v1",
        },
        {
            "arxiv_id": "2501.00001",
            "versioned_arxiv_id": "2501.00001v2",
        },
    ]
)
def test_raw_metadata_identity_mismatch(
    database,
    metadata
):

    with pytest.raises(
        sqlite3.IntegrityError,
        match="metadata identity mismatch"
    ):

        insert_result(
            database,
            metadata=metadata
        )


def test_new_retrieval_result_allowed(database):

    insert_result(database)

    assert database.execute("""
        SELECT COUNT(*)
        FROM specialized_literature_results
    """).fetchone()[0] == 2


def test_database_integrity(database):

    assert database.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0] == "ok"

    assert not database.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

