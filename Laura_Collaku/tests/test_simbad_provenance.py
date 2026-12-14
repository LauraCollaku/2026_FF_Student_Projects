
"""Tests for SIMBAD scientific classification provenance."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.archives.simbad_storage import (
    store_simbad_identity,
    store_classification_provenance,
    get_classification_provenance
)


@pytest.fixture
def test_db(tmp_path):

    database_path = tmp_path / "test_provenance.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    with get_connection(database_path) as connection:

        connection.execute(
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
            (1, "Andromeda Galaxy", "Galaxy", 10.6847, 41.2687)
        )

    store_simbad_identity(
        object_id=1,
        simbad_oid=1575544,
        main_id="M  31",
        primary_type="AGN",
        source_server="simbad.harvard.edu",
        database_path=database_path
    )

    return database_path


@pytest.fixture
def sample_record():

    return {
        "oid": 1575544,
        "reported_type": "G",
        "bibcode": "2013ApJS..207...36H",
        "comments": "from bibcode"
    }


def test_store_provenance(test_db, sample_record):

    inserted = store_classification_provenance(
        1575544, [sample_record], test_db
    )

    assert inserted == 1


def test_retrieve_provenance(test_db, sample_record):

    store_classification_provenance(
        1575544, [sample_record], test_db
    )

    records = get_classification_provenance(
        1575544, test_db
    )

    assert len(records) == 1
    assert records[0]["reported_type"] == "G"
    assert records[0]["bibcode"] == "2013ApJS..207...36H"
    assert records[0]["comments"] == "from bibcode"


def test_multiple_references(test_db, sample_record):

    second_record = sample_record.copy()
    second_record["bibcode"] = "2015ApJS..218...10V"

    inserted = store_classification_provenance(
        1575544,
        [sample_record, second_record],
        test_db
    )

    assert inserted == 2

    records = get_classification_provenance(
        1575544, test_db
    )

    assert len(records) == 2


def test_duplicate_provenance(test_db, sample_record):

    first = store_classification_provenance(
        1575544, [sample_record], test_db
    )

    second = store_classification_provenance(
        1575544, [sample_record], test_db
    )

    assert first == 1
    assert second == 0

    assert len(
        get_classification_provenance(1575544, test_db)
    ) == 1


def test_duplicate_within_batch(test_db, sample_record):

    inserted = store_classification_provenance(
        1575544,
        [sample_record, sample_record],
        test_db
    )

    assert inserted == 1


def test_missing_optional_fields(test_db, sample_record):

    sample_record["bibcode"] = None
    sample_record["comments"] = None

    store_classification_provenance(
        1575544, [sample_record], test_db
    )

    record = get_classification_provenance(
        1575544, test_db
    )[0]

    assert record["bibcode"] is None
    assert record["comments"] is None


def test_duplicate_with_missing_fields(
    test_db, sample_record
):

    sample_record["bibcode"] = None
    sample_record["comments"] = None

    inserted = store_classification_provenance(
        1575544,
        [sample_record, sample_record],
        test_db
    )

    assert inserted == 1


def test_normalize_missing_fields(test_db, sample_record):

    sample_record["bibcode"] = "   "
    sample_record["comments"] = "--"

    store_classification_provenance(
        1575544, [sample_record], test_db
    )

    record = get_classification_provenance(
        1575544, test_db
    )[0]

    assert record["bibcode"] is None
    assert record["comments"] is None


def test_reject_wrong_object(test_db, sample_record):

    sample_record["oid"] = 999999

    with pytest.raises(ValueError):

        store_classification_provenance(
            1575544, [sample_record], test_db
        )


def test_reject_missing_classification(
    test_db, sample_record
):

    sample_record["reported_type"] = ""

    with pytest.raises(ValueError):

        store_classification_provenance(
            1575544, [sample_record], test_db
        )


def test_reject_unknown_identity(test_db, sample_record):

    sample_record["oid"] = 999999

    with pytest.raises(ValueError):

        store_classification_provenance(
            999999, [sample_record], test_db
        )


def test_empty_batch(test_db):

    inserted = store_classification_provenance(
        1575544, [], test_db
    )

    assert inserted == 0


def test_empty_provenance_retrieval(test_db):

    assert get_classification_provenance(
        1575544, test_db
    ) == []


def test_reject_invalid_ids(test_db, sample_record):

    for value in (0, -1, True, None, "123", 1.5):

        with pytest.raises(ValueError):

            store_classification_provenance(
                value, [sample_record], test_db
            )

        with pytest.raises(ValueError):

            get_classification_provenance(
                value, test_db
            )


def test_invalid_batch_preserves_database(
    test_db, sample_record
):

    invalid_record = sample_record.copy()
    invalid_record["reported_type"] = ""

    with pytest.raises(ValueError):

        store_classification_provenance(
            1575544,
            [sample_record, invalid_record],
            test_db
        )

    assert get_classification_provenance(
        1575544, test_db
    ) == []


def test_cascade_provenance_deletion(
    test_db, sample_record
):

    store_classification_provenance(
        1575544, [sample_record], test_db
    )

    with get_connection(test_db) as connection:

        connection.execute(
            """
            DELETE FROM astronomical_objects
            WHERE object_id = ?
            """,
            (1,)
        )

    assert get_classification_provenance(
        1575544, test_db
    ) == []
