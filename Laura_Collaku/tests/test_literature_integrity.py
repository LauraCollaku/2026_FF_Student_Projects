"""Tests for atomic literature ingestion and provenance."""

import sqlite3

import pytest

from src.cosmic_discovery.database import get_connection
from src.cosmic_discovery.schema import apply_migrations
from src.cosmic_discovery.publications import register_publication

from src.cosmic_discovery.literature_registration import (
    register_retrieved_publication,
    PublicationIdentityConflict,
)

from src.cosmic_discovery import literature_discovery as ld


@pytest.fixture
def protected_database(scientific_database):

    apply_migrations(
        scientific_database,
        target_version="042"
    )

    return scientific_database


@pytest.fixture
def record():

    return {
        "provider": "arxiv",
        "arxiv_id": "2611.12345",
        "versioned_arxiv_id": "2611.12345v1",
        "source_version": "v1",
        "title": "Synthetic Cygnus X-1 research",
        "abstract": "Synthetic study of Cygnus X-1.",
        "doi": "10.0000/synthetic-integrity",
        "authors": [
            {"author_name": "Synthetic Author"}
        ],
        "published": "2026-11-01T00:00:00Z",
        "updated": "2026-11-01T00:00:00Z",
        "journal_reference": None,
        "categories": ["astro-ph.HE"],
        "source_url": "https://arxiv.org/abs/2611.12345v1",
    }


TABLES = [
    "scientific_publications",
    "publication_identifiers",
    "publication_authors",
    "literature_searches",
    "literature_search_results",
    "entity_publications",
]


def counts(database):

    with get_connection(database) as connection:

        return {
            table: connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]
            for table in TABLES
        }


def test_external_transaction_rollback(
    protected_database,
):

    before = counts(protected_database)

    with pytest.raises(RuntimeError):

        with get_connection(
            protected_database
        ) as connection:

            connection.execute("BEGIN IMMEDIATE")

            register_publication(
                "Rollback experiment",
                "preprint",
                identifiers=[
                    ("arxiv", "2611.55555")
                ],
                connection=connection
            )

            raise RuntimeError("Simulated failure")

    assert counts(protected_database) == before


def test_external_transaction_commit(
    protected_database,
):

    before = counts(protected_database)

    with get_connection(
        protected_database
    ) as connection:

        connection.execute("BEGIN IMMEDIATE")

        register_publication(
            "Commit experiment",
            "preprint",
            connection=connection
        )

    after = counts(protected_database)

    assert after["scientific_publications"] == (
        before["scientific_publications"] + 1
    )


def test_inactive_external_transaction(
    protected_database,
):

    with get_connection(
        protected_database
    ) as connection:

        with pytest.raises(ValueError):

            register_publication(
                "Invalid transaction",
                "preprint",
                connection=connection
            )


def test_ambiguous_connection_arguments(
    protected_database,
):

    with get_connection(
        protected_database
    ) as connection:

        connection.execute("BEGIN IMMEDIATE")

        with pytest.raises(ValueError):

            register_publication(
                "Ambiguous transaction",
                "preprint",
                connection=connection,
                database_path=protected_database
            )


def test_new_identifier_requires_reconciliation(
    protected_database,
    record,
):

    first = dict(record)

    first["doi"] = None

    register_retrieved_publication(
        first,
        database_path=protected_database
    )

    before = counts(protected_database)

    with pytest.raises(PublicationIdentityConflict):

        register_retrieved_publication(
            record,
            database_path=protected_database
        )

    assert counts(protected_database) == before


def test_complete_ingestion_rollback(
    protected_database,
    record,
    monkeypatch,
):

    second = dict(record)

    second["arxiv_id"] = "2611.99999"
    second["versioned_arxiv_id"] = "2611.99999v1"
    second["doi"] = "10.0000/second-publication"
    second["title"] = ""

    monkeypatch.setattr(
        ld,
        "search_arxiv_publications",
        lambda *args, **kwargs: [record, second]
    )

    before = counts(protected_database)

    with pytest.raises(ValueError):

        ld.discover_scientific_literature(
            3,
            database_path=protected_database
        )

    assert counts(protected_database) == before


def test_result_storage_failure_rollback(
    protected_database,
    record,
    monkeypatch,
):

    with get_connection(
        protected_database
    ) as connection:

        connection.execute(
            """
            CREATE TRIGGER simulated_storage_failure
            BEFORE INSERT ON literature_search_results
            BEGIN
                SELECT RAISE(
                    ABORT,
                    'Simulated storage failure'
                );
            END
            """
        )

    monkeypatch.setattr(
        ld,
        "search_arxiv_publications",
        lambda *args, **kwargs: [record]
    )

    before = counts(protected_database)

    with pytest.raises(sqlite3.IntegrityError):

        ld.discover_scientific_literature(
            3,
            database_path=protected_database
        )

    assert counts(protected_database) == before


@pytest.fixture
def stored_search(
    protected_database,
    record,
    monkeypatch,
):

    monkeypatch.setattr(
        ld,
        "search_arxiv_publications",
        lambda *args, **kwargs: [record]
    )

    result = ld.discover_scientific_literature(
        3,
        database_path=protected_database
    )

    return protected_database, result


@pytest.mark.parametrize(
    "statement",
    [
        """
        UPDATE literature_searches
        SET search_query = 'modified'
        """,
        "DELETE FROM literature_searches",
        """
        UPDATE literature_search_results
        SET relevance_score = 0
        """,
        "DELETE FROM literature_search_results",
        """
        INSERT OR REPLACE INTO literature_searches
        SELECT * FROM literature_searches
        """,
        """
        INSERT OR REPLACE INTO literature_search_results
        SELECT * FROM literature_search_results
        """,
    ]
)
def test_immutable_provenance(
    stored_search,
    statement,
):

    database, result = stored_search

    before = counts(database)

    with pytest.raises(sqlite3.IntegrityError):

        with get_connection(database) as connection:

            connection.execute(statement)

    assert counts(database) == before


def test_conflict_provenance(
    protected_database,
    record,
    monkeypatch,
):

    original = dict(record)

    original["doi"] = None

    register_retrieved_publication(
        original,
        database_path=protected_database
    )

    monkeypatch.setattr(
        ld,
        "search_arxiv_publications",
        lambda *args, **kwargs: [record]
    )

    before = counts(protected_database)

    result = ld.discover_scientific_literature(
        3,
        database_path=protected_database
    )

    item = result["results"][0]

    assert item["ingestion_status"] == "conflict"
    assert item["publication_id"] is None
    assert item["ingestion_notes"]

    assert item["raw_metadata"]["doi"] == record["doi"]

    after = counts(protected_database)

    assert after["entity_publications"] == (
        before["entity_publications"]
    )


def test_protected_cache(stored_search):

    database, original = stored_search

    cached = ld.discover_scientific_literature(
        3,
        database_path=database
    )

    assert cached["from_cache"]
    assert cached["results"] == original["results"]


def test_final_integrity(stored_search):

    database, result = stored_search

    with get_connection(database) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        assert connection.execute(
            "SELECT MAX(version) FROM schema_migrations"
        ).fetchone()[0] == "042"

