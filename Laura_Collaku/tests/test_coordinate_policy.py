"""Tests for astronomical coordinate synchronization policies."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection,
    add_object
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.coordinate_policy import (
    validate_coordinate_sync_policy,
    get_coordinate_sync_policy,
    set_coordinate_sync_policy,
    should_synchronize_coordinates
)

from src.cosmic_discovery.ingestion.importer import (
    import_astronomical_record
)


@pytest.fixture
def test_db(tmp_path):

    path = tmp_path / "coordinate_policy.db"

    initialize_database(path)

    apply_migrations(
        database_path=path,
        target_version="019"
    )

    return path


@pytest.fixture
def object_id(test_db):

    return add_object(
        canonical_name="Test astronomical entity",
        object_type="Unclassified",
        ra_deg=120.0,
        dec_deg=30.0,
        database_path=test_db
    )


def get_coordinates(database_path, object_id):

    with get_connection(database_path) as connection:

        row = connection.execute(
            """
            SELECT ra_deg, dec_deg
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        return tuple(row)


def make_raw_record(ra=120.0, dec=30.0):

    return {
        "requested_identifier": "Test archive object",
        "source_server": "test.simbad",
        "simbad_oid": 999999,
        "identity": [
            {
                "oid": 999999,
                "main_id": "Test archive object",
                "otype": "*",
                "ra": ra,
                "dec": dec,
                "coo_err_maj": None,
                "coo_err_min": None,
                "coo_err_angle": None,
                "coo_wavelength": None,
                "coo_bibcode": None
            }
        ],
        "identifiers": [],
        "classifications": [],
        "provenance": []
    }


@pytest.mark.parametrize(
    "policy",
    ["automatic", "manual"]
)
def test_valid_policies(policy):

    assert validate_coordinate_sync_policy(policy) == policy


@pytest.mark.parametrize(
    "policy",
    [
        None,
        "",
        "invalid",
        "Automatic",
        "MANUAL",
        123,
        True,
        [],
        {}
    ]
)
def test_invalid_policies(policy):

    with pytest.raises(ValueError):

        validate_coordinate_sync_policy(policy)


def test_default_policy(test_db, object_id):

    assert get_coordinate_sync_policy(
        object_id,
        test_db
    ) == "automatic"


def test_set_manual_policy(test_db, object_id):

    result = set_coordinate_sync_policy(
        object_id,
        "manual",
        test_db
    )

    assert result == "manual"

    assert get_coordinate_sync_policy(
        object_id,
        test_db
    ) == "manual"


def test_restore_automatic_policy(test_db, object_id):

    set_coordinate_sync_policy(
        object_id,
        "manual",
        test_db
    )

    set_coordinate_sync_policy(
        object_id,
        "automatic",
        test_db
    )

    assert get_coordinate_sync_policy(
        object_id,
        test_db
    ) == "automatic"


def test_policy_change_preserves_coordinates(
    test_db,
    object_id
):

    before = get_coordinates(test_db, object_id)

    set_coordinate_sync_policy(
        object_id,
        "manual",
        test_db
    )

    after = get_coordinates(test_db, object_id)

    assert before == after


def test_nonexistent_entity(test_db):

    with pytest.raises(ValueError):

        get_coordinate_sync_policy(
            999999,
            test_db
        )

    with pytest.raises(ValueError):

        set_coordinate_sync_policy(
            999999,
            "manual",
            test_db
        )


@pytest.mark.parametrize(
    "object_id",
    [None, True, False, 0, -1, 1.5, "1"]
)
def test_invalid_object_ids(test_db, object_id):

    with pytest.raises(ValueError):

        get_coordinate_sync_policy(
            object_id,
            test_db
        )

    with pytest.raises(ValueError):

        set_coordinate_sync_policy(
            object_id,
            "manual",
            test_db
        )


@pytest.mark.parametrize(
    "policy, expected",
    [
        ("automatic", True),
        ("manual", False)
    ]
)
def test_synchronization_decision(
    test_db,
    object_id,
    policy,
    expected
):

    set_coordinate_sync_policy(
        object_id,
        policy,
        test_db
    )

    with get_connection(test_db) as connection:

        assert should_synchronize_coordinates(
            connection,
            object_id
        ) is expected


def test_automatic_reimport_updates_coordinates(test_db):

    first = import_astronomical_record(
        make_raw_record(120.0, 30.0),
        database_path=test_db
    )

    second = import_astronomical_record(
        make_raw_record(121.0, 31.0),
        database_path=test_db
    )

    assert first["object_id"] == second["object_id"]

    assert second["created"] is False

    assert get_coordinates(
        test_db,
        first["object_id"]
    ) == (121.0, 31.0)


def test_manual_reimport_preserves_coordinates(test_db):

    result = import_astronomical_record(
        make_raw_record(120.0, 30.0),
        database_path=test_db
    )

    object_id = result["object_id"]

    set_coordinate_sync_policy(
        object_id,
        "manual",
        test_db
    )

    import_astronomical_record(
        make_raw_record(121.0, 31.0),
        database_path=test_db
    )

    assert get_coordinates(
        test_db,
        object_id
    ) == (120.0, 30.0)


def test_manual_policy_preserves_missing_coordinates(test_db):

    result = import_astronomical_record(
        make_raw_record(),
        database_path=test_db
    )

    object_id = result["object_id"]

    set_coordinate_sync_policy(
        object_id,
        "manual",
        test_db
    )

    with get_connection(test_db) as connection:

        connection.execute(
            """
            UPDATE astronomical_objects
            SET ra_deg = NULL,
                dec_deg = NULL
            WHERE object_id = ?
            """,
            (object_id,)
        )

    import_astronomical_record(
        make_raw_record(121.0, 31.0),
        database_path=test_db
    )

    assert get_coordinates(
        test_db,
        object_id
    ) == (None, None)


def test_manual_policy_still_updates_raw_astrometry(test_db):

    result = import_astronomical_record(
        make_raw_record(120.0, 30.0),
        database_path=test_db
    )

    set_coordinate_sync_policy(
        result["object_id"],
        "manual",
        test_db
    )

    import_astronomical_record(
        make_raw_record(121.0, 31.0),
        database_path=test_db
    )

    with get_connection(test_db) as connection:

        row = connection.execute(
            """
            SELECT ra_deg, dec_deg
            FROM simbad_astrometry
            WHERE simbad_oid = ?
            """,
            (999999,)
        ).fetchone()

        assert tuple(row) == (121.0, 31.0)

    assert get_coordinates(
        test_db,
        result["object_id"]
    ) == (120.0, 30.0)


def test_reenabled_automatic_synchronization(test_db):

    result = import_astronomical_record(
        make_raw_record(),
        database_path=test_db
    )

    object_id = result["object_id"]

    set_coordinate_sync_policy(
        object_id,
        "manual",
        test_db
    )

    import_astronomical_record(
        make_raw_record(121.0, 31.0),
        database_path=test_db
    )

    set_coordinate_sync_policy(
        object_id,
        "automatic",
        test_db
    )

    import_astronomical_record(
        make_raw_record(122.0, 32.0),
        database_path=test_db
    )

    assert get_coordinates(
        test_db,
        object_id
    ) == (122.0, 32.0)


def test_historical_schema_compatibility(tmp_path):

    path = tmp_path / "historical.db"

    initialize_database(path)

    apply_migrations(
        database_path=path,
        target_version="018"
    )

    result = import_astronomical_record(
        make_raw_record(),
        database_path=path
    )

    object_id = result["object_id"]

    with pytest.raises(RuntimeError):

        get_coordinate_sync_policy(
            object_id,
            path
        )

    with pytest.raises(RuntimeError):

        set_coordinate_sync_policy(
            object_id,
            "manual",
            path
        )

    import_astronomical_record(
        make_raw_record(121.0, 31.0),
        database_path=path
    )

    assert get_coordinates(
        path,
        object_id
    ) == (121.0, 31.0)


def test_database_integrity(test_db):

    result = import_astronomical_record(
        make_raw_record(),
        database_path=test_db
    )

    set_coordinate_sync_policy(
        result["object_id"],
        "manual",
        test_db
    )

    import_astronomical_record(
        make_raw_record(121.0, 31.0),
        database_path=test_db
    )

    with get_connection(test_db) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
