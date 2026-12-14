"""Tests for scientific classification integrity safeguards."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    add_object,
    add_classification,
    assign_classification,
    set_primary_classification,
    get_connection
)

from src.cosmic_discovery.schema import (
    apply_migrations,
    get_applied_migrations
)


# ============================================================
# FIXTURES
# ============================================================


@pytest.fixture
def test_db(tmp_path):

    db = tmp_path / "safeguards_test.db"

    initialize_database(db)
    apply_migrations(db)

    return db


@pytest.fixture
def legacy_db(tmp_path):

    db = tmp_path / "legacy_test.db"

    initialize_database(db)

    apply_migrations(
        db,
        target_version="012"
    )

    return db


# ============================================================
# MIGRATION MANAGEMENT
# ============================================================


def test_historical_migration(legacy_db):

    assert get_applied_migrations(legacy_db) == {
        f"{number:03d}"
        for number in range(1, 13)
    }


def test_repeated_historical_migration(legacy_db):

    before = get_applied_migrations(legacy_db)

    apply_migrations(
        legacy_db,
        target_version="012"
    )

    assert get_applied_migrations(legacy_db) == before


def test_upgrade_from_historical_schema(legacy_db):

    apply_migrations(legacy_db)

    applied = get_applied_migrations(legacy_db)

    assert "013" in applied
    assert "014" in applied


def test_downgrade_is_rejected(test_db):

    before = get_applied_migrations(test_db)

    with pytest.raises(
        ValueError,
        match="Cannot migrate backwards"
    ):

        apply_migrations(
            test_db,
            target_version="012"
        )

    assert get_applied_migrations(test_db) == before


@pytest.mark.parametrize(
    "target",
    ["999", "", 12, True, False, [], {}]
)
def test_invalid_migration_target(test_db, target):

    before = get_applied_migrations(test_db)

    with pytest.raises(
        ValueError,
        match="Invalid target migration version"
    ):

        apply_migrations(
            test_db,
            target_version=target
        )

    assert get_applied_migrations(test_db) == before


# ============================================================
# LEGACY API PROTECTION
# ============================================================


@pytest.mark.parametrize(
    "is_primary",
    [True, False]
)
def test_legacy_assignment_is_blocked(
    test_db,
    is_primary
):

    object_id = add_object(
        "Synthetic galaxy",
        "Unclassified",
        database_path=test_db
    )

    classification_id = add_classification(
        "Synthetic classification",
        "Synthetic group",
        database_path=test_db
    )

    with pytest.raises(
        ValueError,
        match="Legacy classification writes are disabled"
    ):

        assign_classification(
            object_id,
            classification_id,
            is_primary=is_primary,
            database_path=test_db
        )

    with get_connection(test_db) as connection:

        assert connection.execute(
            """
            SELECT COUNT(*)
            FROM object_classifications
            """
        ).fetchone()[0] == 0


def test_legacy_primary_selection_is_blocked(test_db):

    object_id = add_object(
        "Synthetic galaxy",
        "Unclassified",
        database_path=test_db
    )

    classification_id = add_classification(
        "Synthetic classification",
        "Synthetic group",
        database_path=test_db
    )

    with pytest.raises(
        ValueError,
        match="Legacy classification writes are disabled"
    ):

        set_primary_classification(
            object_id,
            classification_id,
            database_path=test_db
        )


def test_historical_assignment_remains_available(legacy_db):

    object_id = add_object(
        "Synthetic galaxy",
        "Galaxy",
        database_path=legacy_db
    )

    classification_id = add_classification(
        "Synthetic classification",
        "Synthetic group",
        database_path=legacy_db
    )

    assign_classification(
        object_id,
        classification_id,
        database_path=legacy_db
    )

    with get_connection(legacy_db) as connection:

        row = connection.execute(
            """
            SELECT classification_id, is_primary
            FROM object_classifications
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        assert row["classification_id"] == classification_id
        assert row["is_primary"] == 1


def test_historical_primary_selection_remains_available(
    legacy_db
):

    object_id = add_object(
        "Synthetic galaxy",
        "Galaxy",
        database_path=legacy_db
    )

    first_id = add_classification(
        "First classification",
        "Synthetic group",
        database_path=legacy_db
    )

    second_id = add_classification(
        "Second classification",
        "Synthetic group",
        database_path=legacy_db
    )

    for classification_id in (first_id, second_id):

        assign_classification(
            object_id,
            classification_id,
            database_path=legacy_db
        )

    set_primary_classification(
        object_id,
        second_id,
        database_path=legacy_db
    )

    with get_connection(legacy_db) as connection:

        row = connection.execute(
            """
            SELECT classification_id
            FROM object_classifications
            WHERE object_id = ?
              AND is_primary = 1
            """,
            (object_id,)
        ).fetchone()

        assert row["classification_id"] == second_id


def test_legacy_api_is_blocked_after_upgrade(legacy_db):

    object_id = add_object(
        "Synthetic galaxy",
        "Galaxy",
        database_path=legacy_db
    )

    classification_id = add_classification(
        "Synthetic classification",
        "Synthetic group",
        database_path=legacy_db
    )

    apply_migrations(legacy_db)

    with pytest.raises(
        ValueError,
        match="Legacy classification writes are disabled"
    ):

        assign_classification(
            object_id,
            classification_id,
            database_path=legacy_db
        )


# ============================================================
# DATABASE INTEGRITY
# ============================================================


@pytest.mark.parametrize(
    "fixture_name",
    ["test_db", "legacy_db"]
)
def test_database_integrity(request, fixture_name):

    db = request.getfixturevalue(fixture_name)

    with get_connection(db) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
