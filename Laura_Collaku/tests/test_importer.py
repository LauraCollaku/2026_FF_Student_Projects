
"""Tests for transactional astronomical object ingestion."""

import sqlite3

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.ingestion import importer

from src.cosmic_discovery.ingestion.importer import (
    import_astronomical_record,
    import_simbad_object
)


@pytest.fixture
def test_db(tmp_path):

    database_path = tmp_path / "test_importer.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    return database_path


@pytest.fixture
def raw_record():

    return {
        "requested_identifier": "M 31",
        "source_server": "simbad.harvard.edu",
        "simbad_oid": 1575544,

        "identity": [{
            "oid": 1575544,
            "main_id": "M  31",
            "otype": "AGN",
            "ra": 10.684708333333333,
            "dec": 41.26875,
            "coo_err_maj": None,
            "coo_err_min": None,
            "coo_err_angle": None,
            "coo_wavelength": "I",
            "coo_bibcode": "2006AJ....131.1163S"
        }],

        "identifiers": [
            {"identifier": "M  31"},
            {"identifier": "NGC   224"},
            {"identifier": "NAME Andromeda Galaxy"}
        ],

        "classifications": [
            {"otypes": "G|AGN|QSO"}
        ],

        "provenance": [{
            "oid": 1575544,
            "reported_type": "G",
            "bibcode": "2013ApJS..207...36H",
            "comments": "from bibcode"
        }]
    }


def database_counts(database_path):
    """Count records in all ingestion-related tables."""

    tables = (
        "astronomical_objects",
        "simbad_objects",
        "simbad_astrometry",
        "simbad_identifiers",
        "simbad_associated_classifications",
        "simbad_classification_provenance"
    )

    with get_connection(database_path) as connection:

        return {
            table: connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

            for table in tables
        }


def test_first_import(test_db, raw_record):

    result = import_astronomical_record(
        raw_record, test_db
    )

    assert result["created"] is True
    assert result["object_id"] > 0
    assert result["simbad_oid"] == 1575544
    assert result["main_id"] == "M  31"


def test_complete_metadata_storage(test_db, raw_record):

    import_astronomical_record(raw_record, test_db)

    assert database_counts(test_db) == {
        "astronomical_objects": 1,
        "simbad_objects": 1,
        "simbad_astrometry": 1,
        "simbad_identifiers": 3,
        "simbad_associated_classifications": 3,
        "simbad_classification_provenance": 1
    }


def test_repeated_import(test_db, raw_record):

    first = import_astronomical_record(
        raw_record, test_db
    )

    original_counts = database_counts(test_db)

    second = import_astronomical_record(
        raw_record, test_db
    )

    assert first["created"] is True
    assert second["created"] is False
    assert first["object_id"] == second["object_id"]

    assert database_counts(test_db) == original_counts


def test_import_through_alternative_identifier(
    test_db, raw_record
):

    first = import_astronomical_record(
        raw_record, test_db
    )

    raw_record["requested_identifier"] = "NGC 224"

    second = import_astronomical_record(
        raw_record, test_db
    )

    assert second["created"] is False
    assert first["object_id"] == second["object_id"]


def test_provisional_internal_classification(
    test_db, raw_record
):

    result = import_astronomical_record(
        raw_record, test_db
    )

    with get_connection(test_db) as connection:

        internal = connection.execute(
            """
            SELECT object_type
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (result["object_id"],)
        ).fetchone()

        external = connection.execute(
            """
            SELECT primary_type
            FROM simbad_objects
            WHERE simbad_oid = ?
            """,
            (1575544,)
        ).fetchone()

    assert internal["object_type"] == "Unclassified"
    assert external["primary_type"] == "AGN"


def test_astrometric_metadata(test_db, raw_record):

    import_astronomical_record(raw_record, test_db)

    with get_connection(test_db) as connection:

        row = connection.execute(
            """
            SELECT *
            FROM simbad_astrometry
            WHERE simbad_oid = ?
            """,
            (1575544,)
        ).fetchone()

    assert row["ra_deg"] == 10.684708333333333
    assert row["dec_deg"] == 41.26875

    assert row["error_major_mas"] is None
    assert row["error_minor_mas"] is None
    assert row["error_angle_deg"] is None

    assert row["wavelength"] == "I"
    assert row["bibcode"] == "2006AJ....131.1163S"


def test_coordinate_update(test_db, raw_record):

    result = import_astronomical_record(
        raw_record, test_db
    )

    raw_record["identity"][0]["ra"] = 10.685
    raw_record["identity"][0]["dec"] = 41.269

    import_astronomical_record(raw_record, test_db)

    with get_connection(test_db) as connection:

        internal = connection.execute(
            """
            SELECT ra_deg, dec_deg
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (result["object_id"],)
        ).fetchone()

        external = connection.execute(
            """
            SELECT ra_deg, dec_deg
            FROM simbad_astrometry
            WHERE simbad_oid = ?
            """,
            (1575544,)
        ).fetchone()

    assert internal["ra_deg"] == 10.685
    assert internal["dec_deg"] == 41.269

    assert external["ra_deg"] == 10.685
    assert external["dec_deg"] == 41.269


def test_preserve_internal_classification(
    test_db, raw_record
):

    result = import_astronomical_record(
        raw_record, test_db
    )

    with get_connection(test_db) as connection:

        connection.execute(
            """
            UPDATE astronomical_objects
            SET object_type = 'Galaxy'
            WHERE object_id = ?
            """,
            (result["object_id"],)
        )

    import_astronomical_record(raw_record, test_db)

    with get_connection(test_db) as connection:

        row = connection.execute(
            """
            SELECT object_type
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (result["object_id"],)
        ).fetchone()

    assert row["object_type"] == "Galaxy"


def test_additional_identifier(test_db, raw_record):

    import_astronomical_record(raw_record, test_db)

    raw_record["identifiers"].append(
        {"identifier": "UGC   454"}
    )

    import_astronomical_record(raw_record, test_db)

    assert database_counts(test_db)[
        "simbad_identifiers"
    ] == 4


def test_additional_classification(test_db, raw_record):

    import_astronomical_record(raw_record, test_db)

    raw_record["classifications"].append(
        {"otypes": "Rad"}
    )

    import_astronomical_record(raw_record, test_db)

    assert database_counts(test_db)[
        "simbad_associated_classifications"
    ] == 4


def test_additional_provenance(test_db, raw_record):

    import_astronomical_record(raw_record, test_db)

    raw_record["provenance"].append({
        "oid": 1575544,
        "reported_type": "G",
        "bibcode": "2015ApJS..218...10V",
        "comments": "from bibcode"
    })

    import_astronomical_record(raw_record, test_db)

    assert database_counts(test_db)[
        "simbad_classification_provenance"
    ] == 2


def test_empty_optional_metadata(test_db, raw_record):

    raw_record["identifiers"] = []
    raw_record["classifications"] = []
    raw_record["provenance"] = []

    result = import_astronomical_record(
        raw_record, test_db
    )

    assert result["created"] is True

    counts = database_counts(test_db)

    assert counts["astronomical_objects"] == 1
    assert counts["simbad_identifiers"] == 0
    assert counts["simbad_associated_classifications"] == 0
    assert counts["simbad_classification_provenance"] == 0


def test_invalid_record_does_not_modify_database(
    test_db, raw_record
):

    raw_record["identity"][0]["ra"] = 400.0

    with pytest.raises(ValueError):

        import_astronomical_record(
            raw_record, test_db
        )

    assert all(
        count == 0
        for count in database_counts(test_db).values()
    )


def test_name_collision(test_db, raw_record):

    with get_connection(test_db) as connection:

        connection.execute(
            """
            INSERT INTO astronomical_objects (
                canonical_name,
                object_type,
                ra_deg,
                dec_deg
            )
            VALUES (?, ?, ?, ?)
            """,
            ("M  31", "Galaxy", 10.6847, 41.26875)
        )

    original_counts = database_counts(test_db)

    with pytest.raises(ValueError):

        import_astronomical_record(
            raw_record, test_db
        )

    assert database_counts(test_db) == original_counts


def test_transaction_rollback(
    test_db, raw_record, monkeypatch
):

    def simulated_failure(connection, record):

        raise sqlite3.OperationalError(
            "Simulated database failure."
        )

    monkeypatch.setattr(
        importer,
        "write_provenance",
        simulated_failure
    )

    with pytest.raises(sqlite3.OperationalError):

        import_astronomical_record(
            raw_record, test_db
        )

    assert all(
        count == 0
        for count in database_counts(test_db).values()
    )


def test_rollback_during_existing_object_update(
    test_db, raw_record, monkeypatch
):

    import_astronomical_record(raw_record, test_db)

    original_counts = database_counts(test_db)

    raw_record["identity"][0]["ra"] = 20.0

    raw_record["identifiers"].append(
        {"identifier": "NEW IDENTIFIER"}
    )

    def simulated_failure(connection, record):

        raise sqlite3.OperationalError(
            "Simulated update failure."
        )

    monkeypatch.setattr(
        importer,
        "write_provenance",
        simulated_failure
    )

    with pytest.raises(sqlite3.OperationalError):

        import_astronomical_record(
            raw_record, test_db
        )

    assert database_counts(test_db) == original_counts

    with get_connection(test_db) as connection:

        row = connection.execute(
            """
            SELECT ra_deg
            FROM simbad_astrometry
            WHERE simbad_oid = ?
            """,
            (1575544,)
        ).fetchone()

    assert row["ra_deg"] == 10.684708333333333


def test_import_result_counts(test_db, raw_record):

    result = import_astronomical_record(
        raw_record, test_db
    )

    assert result["identifier_count"] == 3
    assert result["classification_count"] == 3
    assert result["provenance_count"] == 1


def test_unknown_simbad_object(test_db, monkeypatch):

    monkeypatch.setattr(
        importer,
        "retrieve_astronomical_record",
        lambda identifier: None
    )

    result = import_simbad_object(
        "INVALID_OBJECT", test_db
    )

    assert result is None

    assert all(
        count == 0
        for count in database_counts(test_db).values()
    )


def test_complete_simbad_import(
    test_db, raw_record, monkeypatch
):

    monkeypatch.setattr(
        importer,
        "retrieve_astronomical_record",
        lambda identifier: raw_record
    )

    result = import_simbad_object("M 31", test_db)

    assert result["created"] is True
    assert result["simbad_oid"] == 1575544


def test_cascade_deletion(test_db, raw_record):

    result = import_astronomical_record(
        raw_record, test_db
    )

    with get_connection(test_db) as connection:

        connection.execute(
            """
            DELETE FROM astronomical_objects
            WHERE object_id = ?
            """,
            (result["object_id"],)
        )

    assert all(
        count == 0
        for count in database_counts(test_db).values()
    )
