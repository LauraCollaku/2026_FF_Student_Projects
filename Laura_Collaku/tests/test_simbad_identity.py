
"""Tests for SIMBAD astronomical object identity management."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.archives.simbad_storage import (
    store_simbad_identity,
    get_simbad_identity,
    get_simbad_identity_by_object
)


@pytest.fixture
def test_db(tmp_path):

    database_path = tmp_path / "test_identity.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    with get_connection(database_path) as connection:

        connection.executemany(
            """
            INSERT INTO astronomical_objects (
                object_id,
                canonical_name,
                object_type,
                ra_deg,
                dec_deg
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (1, "Andromeda Galaxy", "Galaxy", 10.6847, 41.2687),
                (2, "Orion Nebula", "Nebula", 83.8221, -5.3911)
            ]
        )

    return database_path


@pytest.fixture
def sample_identity():

    return {
        "object_id": 1,
        "simbad_oid": 1575544,
        "main_id": "M  31",
        "primary_type": "AGN",
        "source_server": "simbad.harvard.edu"
    }


def test_store_identity(test_db, sample_identity):

    result = store_simbad_identity(
        **sample_identity,
        database_path=test_db
    )

    assert result == 1575544


def test_retrieve_identity(test_db, sample_identity):

    store_simbad_identity(
        **sample_identity,
        database_path=test_db
    )

    record = get_simbad_identity(1575544, test_db)

    assert record["object_id"] == 1
    assert record["main_id"] == "M  31"
    assert record["primary_type"] == "AGN"
    assert record["source_server"] == "simbad.harvard.edu"


def test_retrieve_by_internal_object(test_db, sample_identity):

    store_simbad_identity(
        **sample_identity,
        database_path=test_db
    )

    record = get_simbad_identity_by_object(1, test_db)

    assert record["simbad_oid"] == 1575544


def test_missing_identity(test_db):

    assert get_simbad_identity(999999, test_db) is None


def test_missing_object_mapping(test_db):

    assert get_simbad_identity_by_object(1, test_db) is None


def test_update_identity(test_db, sample_identity):

    store_simbad_identity(
        **sample_identity,
        database_path=test_db
    )

    sample_identity["primary_type"] = "G"

    store_simbad_identity(
        **sample_identity,
        database_path=test_db
    )

    record = get_simbad_identity(1575544, test_db)

    assert record["primary_type"] == "G"


def test_repeated_storage_no_duplicates(test_db, sample_identity):

    for _ in range(3):

        store_simbad_identity(
            **sample_identity,
            database_path=test_db
        )

    with get_connection(test_db) as connection:

        count = connection.execute(
            "SELECT COUNT(*) FROM simbad_objects"
        ).fetchone()[0]

    assert count == 1


def test_reject_conflicting_simbad_identity(
    test_db, sample_identity
):

    store_simbad_identity(
        **sample_identity,
        database_path=test_db
    )

    sample_identity["object_id"] = 2

    with pytest.raises(ValueError):

        store_simbad_identity(
            **sample_identity,
            database_path=test_db
        )

    record = get_simbad_identity(1575544, test_db)

    assert record["object_id"] == 1


def test_reject_conflicting_internal_mapping(
    test_db, sample_identity
):

    store_simbad_identity(
        **sample_identity,
        database_path=test_db
    )

    sample_identity["simbad_oid"] = 999999

    with pytest.raises(ValueError):

        store_simbad_identity(
            **sample_identity,
            database_path=test_db
        )


def test_reject_nonexistent_internal_object(
    test_db, sample_identity
):

    sample_identity["object_id"] = 999

    with pytest.raises(ValueError):

        store_simbad_identity(
            **sample_identity,
            database_path=test_db
        )


def test_reject_invalid_ids(test_db, sample_identity):

    for field in ("object_id", "simbad_oid"):

        for value in (0, -1, True, None, "123", 1.5):

            invalid_identity = sample_identity.copy()
            invalid_identity[field] = value

            with pytest.raises(ValueError):

                store_simbad_identity(
                    **invalid_identity,
                    database_path=test_db
                )


def test_reject_invalid_text_fields(test_db, sample_identity):

    for field in ("main_id", "primary_type", "source_server"):

        for value in ("", "   ", None, 123):

            invalid_identity = sample_identity.copy()
            invalid_identity[field] = value

            with pytest.raises(ValueError):

                store_simbad_identity(
                    **invalid_identity,
                    database_path=test_db
                )


def test_reject_invalid_lookup_ids(test_db):

    for value in (0, -1, True, None, "123", 1.5):

        with pytest.raises(ValueError):
            get_simbad_identity(value, test_db)

        with pytest.raises(ValueError):
            get_simbad_identity_by_object(value, test_db)


def test_cascade_identity_deletion(test_db, sample_identity):

    store_simbad_identity(
        **sample_identity,
        database_path=test_db
    )

    with get_connection(test_db) as connection:

        connection.execute(
            """
            DELETE FROM astronomical_objects
            WHERE object_id = ?
            """,
            (1,)
        )

    assert get_simbad_identity(1575544, test_db) is None
