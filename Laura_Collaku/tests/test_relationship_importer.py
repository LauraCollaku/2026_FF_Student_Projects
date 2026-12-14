
"""Tests for transactional SIMBAD relationship ingestion."""

import sqlite3

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.ingestion.relationship_importer import (
    import_hierarchical_relationships,
    import_simbad_relationships
)


SERVER = "simbad.harvard.edu"


@pytest.fixture
def test_db(tmp_path):

    database_path = tmp_path / "test.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    return database_path


@pytest.fixture
def raw_link():

    return {
        "child_oid": 4485496,
        "child_name": "KHM31 288",
        "child_type": "Cl*",
        "parent_oid": 1575544,
        "parent_name": "M  31",
        "parent_type": "AGN",
        "membership": 100,
        "link_bibcode": "2008PASP..120....1K"
    }


def get_stored_links(database_path):

    with get_connection(database_path) as connection:

        rows = connection.execute(
            """
            SELECT *
            FROM simbad_hierarchical_links
            ORDER BY link_id
            """
        ).fetchall()

    return [dict(row) for row in rows]


def test_first_import(test_db, raw_link):

    result = import_hierarchical_relationships(
        [raw_link],
        SERVER,
        database_path=test_db
    )

    assert result == {
        "retrieved_count": 1,
        "normalized_count": 1,
        "inserted_count": 1,
        "existing_count": 0
    }

    assert len(get_stored_links(test_db)) == 1


def test_complete_metadata_storage(test_db, raw_link):

    import_hierarchical_relationships(
        [raw_link],
        SERVER,
        database_path=test_db
    )

    stored = get_stored_links(test_db)[0]

    for field in (
        "child_oid",
        "child_name",
        "child_type",
        "parent_oid",
        "parent_name",
        "parent_type",
        "link_bibcode"
    ):

        assert stored[field] == raw_link[field]

    assert stored["membership_probability"] == 100
    assert stored["source_server"] == SERVER
    assert stored["retrieved_at"] is not None


def test_repeated_import(test_db, raw_link):

    for _ in range(3):

        result = import_hierarchical_relationships(
            [raw_link],
            SERVER,
            database_path=test_db
        )

    assert result["inserted_count"] == 0
    assert result["existing_count"] == 1

    assert len(get_stored_links(test_db)) == 1


def test_duplicates_within_batch(test_db, raw_link):

    result = import_hierarchical_relationships(
        [raw_link, raw_link.copy()],
        SERVER,
        database_path=test_db
    )

    assert result["retrieved_count"] == 2
    assert result["normalized_count"] == 1
    assert result["inserted_count"] == 1
    assert result["existing_count"] == 0


def test_multiple_distinct_links(test_db, raw_link):

    second = raw_link.copy()
    second["child_oid"] = 4485515
    second["child_name"] = "KHM31 306"

    result = import_hierarchical_relationships(
        [raw_link, second],
        SERVER,
        database_path=test_db
    )

    assert result["inserted_count"] == 2
    assert len(get_stored_links(test_db)) == 2


def test_mixed_existing_and_new_links(test_db, raw_link):

    import_hierarchical_relationships(
        [raw_link],
        SERVER,
        database_path=test_db
    )

    second = raw_link.copy()
    second["child_oid"] = 4485515

    result = import_hierarchical_relationships(
        [raw_link, second],
        SERVER,
        database_path=test_db
    )

    assert result["inserted_count"] == 1
    assert result["existing_count"] == 1


def test_conflicting_membership_preserved(test_db, raw_link):

    second = raw_link.copy()
    second["membership"] = 0

    import_hierarchical_relationships(
        [raw_link, second],
        SERVER,
        database_path=test_db
    )

    stored = get_stored_links(test_db)

    assert len(stored) == 2

    assert {
        row["membership_probability"]
        for row in stored
    } == {0, 100}


def test_distinct_bibliographic_references(test_db, raw_link):

    second = raw_link.copy()
    second["link_bibcode"] = "Synthetic reference"

    import_hierarchical_relationships(
        [raw_link, second],
        SERVER,
        database_path=test_db
    )

    assert len(get_stored_links(test_db)) == 2


def test_missing_membership_storage(test_db, raw_link):

    raw_link["membership"] = None

    import_hierarchical_relationships(
        [raw_link],
        SERVER,
        database_path=test_db
    )

    assert get_stored_links(
        test_db
    )[0]["membership_probability"] is None


def test_zero_membership_storage(test_db, raw_link):

    raw_link["membership"] = 0

    import_hierarchical_relationships(
        [raw_link],
        SERVER,
        database_path=test_db
    )

    assert get_stored_links(
        test_db
    )[0]["membership_probability"] == 0


def test_zero_and_null_are_distinct(test_db, raw_link):

    zero = raw_link.copy()
    zero["membership"] = 0

    missing = raw_link.copy()
    missing["membership"] = None

    import_hierarchical_relationships(
        [zero, missing],
        SERVER,
        database_path=test_db
    )

    assert len(get_stored_links(test_db)) == 2


def test_missing_reference_deduplication(test_db, raw_link):

    raw_link["link_bibcode"] = None
    raw_link["membership"] = None

    for _ in range(2):

        import_hierarchical_relationships(
            [raw_link],
            SERVER,
            database_path=test_db
        )

    assert len(get_stored_links(test_db)) == 1


def test_source_provenance_preserved(test_db, raw_link):

    for server in (
        SERVER,
        "simbad.cds.unistra.fr"
    ):

        import_hierarchical_relationships(
            [raw_link],
            server,
            database_path=test_db
        )

    stored = get_stored_links(test_db)

    assert len(stored) == 2

    assert {
        row["source_server"]
        for row in stored
    } == {
        SERVER,
        "simbad.cds.unistra.fr"
    }


def test_empty_import(test_db):

    result = import_hierarchical_relationships(
        [],
        SERVER,
        database_path=test_db
    )

    assert result == {
        "retrieved_count": 0,
        "normalized_count": 0,
        "inserted_count": 0,
        "existing_count": 0
    }


def test_invalid_batch_no_writes(test_db, raw_link):

    invalid = raw_link.copy()
    invalid["membership"] = 150

    with pytest.raises(ValueError):

        import_hierarchical_relationships(
            [raw_link, invalid],
            SERVER,
            database_path=test_db
        )

    assert get_stored_links(test_db) == []


def test_transaction_rollback(test_db, raw_link):

    second = raw_link.copy()
    second["child_oid"] = 999999

    with get_connection(test_db) as connection:

        connection.execute(
            """
            CREATE TRIGGER simulated_link_failure

            BEFORE INSERT ON simbad_hierarchical_links

            WHEN NEW.child_oid = 999999

            BEGIN
                SELECT RAISE(
                    ABORT,
                    'Simulated link insertion failure'
                );
            END;
            """
        )

    with pytest.raises(
        sqlite3.IntegrityError,
        match="Simulated link insertion failure"
    ):

        import_hierarchical_relationships(
            [raw_link, second],
            SERVER,
            database_path=test_db
        )

    assert get_stored_links(test_db) == []


def test_import_without_endpoint_objects(test_db, raw_link):

    import_hierarchical_relationships(
        [raw_link],
        SERVER,
        database_path=test_db
    )

    with get_connection(test_db) as connection:

        count = connection.execute(
            "SELECT COUNT(*) FROM astronomical_objects"
        ).fetchone()[0]

    assert count == 0
    assert len(get_stored_links(test_db)) == 1


def test_no_automatic_scientific_relationships(
    test_db,
    raw_link
):

    import_hierarchical_relationships(
        [raw_link],
        SERVER,
        database_path=test_db
    )

    with get_connection(test_db) as connection:

        count = connection.execute(
            "SELECT COUNT(*) FROM object_relationships"
        ).fetchone()[0]

    assert count == 0


def test_mocked_archive_import(
    test_db,
    raw_link,
    monkeypatch
):

    def mock_query(
        simbad_oid,
        direction,
        limit,
        server
    ):

        assert simbad_oid == 1575544
        assert direction == "parent"
        assert limit == 30
        assert server == SERVER

        return [raw_link]

    monkeypatch.setattr(
        "src.cosmic_discovery.ingestion."
        "relationship_importer."
        "query_hierarchical_relationships",
        mock_query
    )

    result = import_simbad_relationships(
        simbad_oid=1575544,
        direction="parent",
        limit=30,
        database_path=test_db
    )

    assert result["inserted_count"] == 1


def test_database_integrity(test_db, raw_link):

    import_hierarchical_relationships(
        [raw_link],
        SERVER,
        database_path=test_db
    )

    with get_connection(test_db) as connection:

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    assert integrity == "ok"
    assert violations == []
