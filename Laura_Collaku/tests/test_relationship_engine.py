
"""Tests for astronomical relationship creation and retrieval."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.relationships import (
    initialize_relationship_types,
    validate_object_id,
    validate_scientific_status,
    add_object_relationship,
    get_object_relationships
)


@pytest.fixture
def test_db(tmp_path):
    """Create an isolated database with astronomical entities."""

    database_path = tmp_path / "test.db"

    initialize_database(database_path)
    apply_migrations(database_path)
    initialize_relationship_types(database_path)

    objects = (
        (1, "Earth", "Planet"),
        (2, "Sun", "Star"),
        (3, "Moon", "Natural satellite"),
        (4, "Milky Way", "Galaxy"),
        (5, "Andromeda Galaxy", "Galaxy")
    )

    with get_connection(database_path) as connection:

        connection.executemany(
            """
            INSERT INTO astronomical_objects (
                object_id,
                canonical_name,
                object_type
            )
            VALUES (?, ?, ?)
            """,
            objects
        )

    return database_path


def count_relationships(database_path):
    """Count stored canonical relationships."""

    with get_connection(database_path) as connection:

        return connection.execute(
            "SELECT COUNT(*) FROM object_relationships"
        ).fetchone()[0]


# --------------------------------------------------
# Object identifier validation
# --------------------------------------------------

def test_valid_object_id():

    assert validate_object_id(1) == 1


@pytest.mark.parametrize(
    "object_id",
    [0, -1, True, False, None, "1", 1.5]
)
def test_invalid_object_id(object_id):

    with pytest.raises(ValueError):

        validate_object_id(object_id)


# --------------------------------------------------
# Scientific status validation
# --------------------------------------------------

@pytest.mark.parametrize(
    "status",
    [
        "unverified",
        "candidate",
        "supported",
        "disputed",
        "rejected"
    ]
)
def test_valid_scientific_status(status):

    assert validate_scientific_status(status) == status


@pytest.mark.parametrize(
    "status",
    ["", None, 1, "confirmed", "SUPPORTED"]
)
def test_invalid_scientific_status(status):

    with pytest.raises(ValueError):

        validate_scientific_status(status)


# --------------------------------------------------
# Relationship creation
# --------------------------------------------------

def test_create_relationship(test_db):

    relationship_id = add_object_relationship(
        1,
        "orbits",
        2,
        database_path=test_db
    )

    assert relationship_id > 0
    assert count_relationships(test_db) == 1


def test_default_scientific_status(test_db):

    add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    relationships = get_object_relationships(
        1, test_db
    )

    assert relationships[0]["scientific_status"] == (
        "unverified"
    )


def test_relationship_notes(test_db):

    add_object_relationship(
        1,
        "orbits",
        2,
        notes="  Heliocentric orbital relationship.  ",
        database_path=test_db
    )

    result = get_object_relationships(1, test_db)

    assert result[0]["notes"] == (
        "Heliocentric orbital relationship."
    )


def test_empty_notes_become_none(test_db):

    add_object_relationship(
        1, "orbits", 2,
        notes="   ",
        database_path=test_db
    )

    result = get_object_relationships(1, test_db)

    assert result[0]["notes"] is None


def test_invalid_notes(test_db):

    with pytest.raises(ValueError):

        add_object_relationship(
            1, "orbits", 2,
            notes=123,
            database_path=test_db
        )

    assert count_relationships(test_db) == 0


def test_self_relationship_rejected(test_db):

    with pytest.raises(ValueError):

        add_object_relationship(
            1, "orbits", 1,
            database_path=test_db
        )

    assert count_relationships(test_db) == 0


def test_unknown_relationship_type(test_db):

    with pytest.raises(ValueError):

        add_object_relationship(
            1, "unknown_type", 2,
            database_path=test_db
        )

    assert count_relationships(test_db) == 0


@pytest.mark.parametrize(
    "subject,target",
    [(999, 2), (1, 999), (998, 999)]
)
def test_nonexistent_objects(
    test_db,
    subject,
    target
):

    with pytest.raises(ValueError):

        add_object_relationship(
            subject,
            "orbits",
            target,
            database_path=test_db
        )

    assert count_relationships(test_db) == 0


# --------------------------------------------------
# Duplicate prevention
# --------------------------------------------------

def test_duplicate_relationship(test_db):

    first = add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    second = add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    assert first == second
    assert count_relationships(test_db) == 1


def test_duplicate_preserves_notes(test_db):

    add_object_relationship(
        1, "orbits", 2,
        notes="Original notes.",
        database_path=test_db
    )

    add_object_relationship(
        1, "orbits", 2,
        notes="Replacement notes.",
        database_path=test_db
    )

    result = get_object_relationships(1, test_db)

    assert result[0]["notes"] == "Original notes."


def test_duplicate_preserves_status(test_db):

    relationship_id = add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    with get_connection(test_db) as connection:

        connection.execute(
            """
            UPDATE object_relationships
            SET scientific_status = 'candidate'
            WHERE relationship_id = ?
            """,
            (relationship_id,)
        )

    add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    result = get_object_relationships(1, test_db)

    assert result[0]["scientific_status"] == "candidate"


# --------------------------------------------------
# Inverse relationship normalization
# --------------------------------------------------

def test_inverse_relationship_deduplication(test_db):

    first = add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    second = add_object_relationship(
        2, "orbited_by", 1,
        database_path=test_db
    )

    assert first == second
    assert count_relationships(test_db) == 1


def test_inverse_relationship_stored_canonically(test_db):

    add_object_relationship(
        2, "orbited_by", 1,
        database_path=test_db
    )

    with get_connection(test_db) as connection:

        row = connection.execute(
            """
            SELECT
                r.subject_object_id,
                r.target_object_id,
                t.name
            FROM object_relationships AS r
            JOIN relationship_types AS t
                ON r.relationship_type_id =
                   t.relationship_type_id
            """
        ).fetchone()

    assert row["subject_object_id"] == 1
    assert row["target_object_id"] == 2
    assert row["name"] == "orbits"


def test_asymmetric_direction_preserved(test_db):

    first = add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    second = add_object_relationship(
        2, "orbits", 1,
        database_path=test_db
    )

    assert first != second
    assert count_relationships(test_db) == 2


# --------------------------------------------------
# Symmetric relationship normalization
# --------------------------------------------------

@pytest.mark.parametrize(
    "relationship_name",
    [
        "interacts_with",
        "gravitationally_bound_to",
        "merging_with"
    ]
)
def test_symmetric_deduplication(
    test_db,
    relationship_name
):

    first = add_object_relationship(
        4, relationship_name, 5,
        database_path=test_db
    )

    second = add_object_relationship(
        5, relationship_name, 4,
        database_path=test_db
    )

    assert first == second
    assert count_relationships(test_db) == 1


def test_symmetric_canonical_order(test_db):

    add_object_relationship(
        5, "interacts_with", 4,
        database_path=test_db
    )

    with get_connection(test_db) as connection:

        row = connection.execute(
            """
            SELECT subject_object_id, target_object_id
            FROM object_relationships
            """
        ).fetchone()

    assert row["subject_object_id"] == 4
    assert row["target_object_id"] == 5


# --------------------------------------------------
# Perspective-based retrieval
# --------------------------------------------------

def test_subject_perspective(test_db):

    add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    result = get_object_relationships(1, test_db)[0]

    assert result["relationship_name"] == "orbits"
    assert result["connected_object_id"] == 2
    assert result["connected_object_name"] == "Sun"
    assert result["is_symmetric"] is False


def test_target_perspective(test_db):

    add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    result = get_object_relationships(2, test_db)[0]

    assert result["relationship_name"] == "orbited_by"
    assert result["connected_object_id"] == 1
    assert result["connected_object_name"] == "Earth"


def test_both_perspectives_share_identity(test_db):

    add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    earth = get_object_relationships(1, test_db)[0]

    sun = get_object_relationships(2, test_db)[0]

    assert earth["relationship_id"] == sun["relationship_id"]


def test_symmetric_retrieval(test_db):

    add_object_relationship(
        4, "interacts_with", 5,
        database_path=test_db
    )

    first = get_object_relationships(4, test_db)[0]

    second = get_object_relationships(5, test_db)[0]

    assert first["relationship_name"] == "interacts_with"
    assert second["relationship_name"] == "interacts_with"

    assert first["is_symmetric"] is True
    assert second["is_symmetric"] is True

    assert first["connected_object_id"] == 5
    assert second["connected_object_id"] == 4


def test_multiple_relationships(test_db):

    add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    add_object_relationship(
        1, "has_satellite", 3,
        database_path=test_db
    )

    result = get_object_relationships(1, test_db)

    assert len(result) == 2

    assert {
        row["relationship_name"]
        for row in result
    } == {"orbits", "has_satellite"}


def test_entity_without_relationships(test_db):

    assert get_object_relationships(1, test_db) == []


def test_retrieve_nonexistent_entity(test_db):

    with pytest.raises(ValueError):

        get_object_relationships(999, test_db)


def test_unrelated_entities_excluded(test_db):

    add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    add_object_relationship(
        4, "interacts_with", 5,
        database_path=test_db
    )

    result = get_object_relationships(1, test_db)

    assert len(result) == 1
    assert result[0]["connected_object_id"] == 2


# --------------------------------------------------
# Database integrity
# --------------------------------------------------

def test_relationship_cascade_deletion(test_db):

    add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    with get_connection(test_db) as connection:

        connection.execute(
            """
            DELETE FROM astronomical_objects
            WHERE object_id = 1
            """
        )

    assert count_relationships(test_db) == 0


def test_relationship_database_integrity(test_db):

    add_object_relationship(
        1, "orbits", 2,
        database_path=test_db
    )

    add_object_relationship(
        1, "has_satellite", 3,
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
