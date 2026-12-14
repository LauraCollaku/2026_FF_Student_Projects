
"""Tests for the scientific relationship registry."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.relationships import (
    DEFAULT_RELATIONSHIP_TYPES,
    validate_relationship_name,
    validate_relationship_type,
    add_relationship_type,
    get_relationship_type,
    get_all_relationship_types,
    initialize_relationship_types
)


@pytest.fixture
def test_db(tmp_path):
    """Create an isolated scientific test database."""

    database_path = tmp_path / "test.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    return database_path


# --------------------------------------------------
# Relationship name validation
# --------------------------------------------------

def test_valid_relationship_name():

    assert validate_relationship_name(
        "has_component"
    ) == "has_component"


def test_relationship_name_whitespace():

    assert validate_relationship_name(
        "  orbits  "
    ) == "orbits"


@pytest.mark.parametrize(
    "name",
    [
        "",
        " ",
        None,
        123,
        "HasComponent",
        "has component",
        "has-component",
        "123orbits",
        "_orbits",
        "orbits_",
        "has__component"
    ]
)
def test_invalid_relationship_names(name):

    with pytest.raises(ValueError):

        validate_relationship_name(name)


# --------------------------------------------------
# Relationship definition validation
# --------------------------------------------------

def test_valid_asymmetric_definition():

    result = validate_relationship_type(
        "orbits",
        "An entity orbits another entity.",
        "orbited_by",
        False
    )

    assert result == (
        "orbits",
        "An entity orbits another entity.",
        "orbited_by",
        False
    )


def test_valid_symmetric_definition():

    result = validate_relationship_type(
        "interacts_with",
        "Two entities interact.",
        "interacts_with",
        True
    )

    assert result[3] is True


@pytest.mark.parametrize(
    "description",
    ["", " ", None, 123]
)
def test_invalid_description(description):

    with pytest.raises(ValueError):

        validate_relationship_type(
            "orbits",
            description,
            "orbited_by",
            False
        )


@pytest.mark.parametrize(
    "symmetry",
    [0, 1, None, "True"]
)
def test_invalid_symmetry(symmetry):

    with pytest.raises(ValueError):

        validate_relationship_type(
            "orbits",
            "Orbital relationship.",
            "orbited_by",
            symmetry
        )


def test_symmetric_relationship_requires_same_inverse():

    with pytest.raises(ValueError):

        validate_relationship_type(
            "interacts_with",
            "Physical interaction.",
            "interacted_by",
            True
        )


def test_asymmetric_relationship_requires_distinct_inverse():

    with pytest.raises(ValueError):

        validate_relationship_type(
            "orbits",
            "Orbital relationship.",
            "orbits",
            False
        )


# --------------------------------------------------
# Relationship registration
# --------------------------------------------------

def test_add_relationship_type(test_db):

    relationship_id = add_relationship_type(
        "orbits",
        "Orbital relationship.",
        "orbited_by",
        database_path=test_db
    )

    assert isinstance(relationship_id, int)
    assert relationship_id > 0


def test_retrieve_canonical_relationship(test_db):

    initialize_relationship_types(test_db)

    result = get_relationship_type(
        "orbits",
        test_db
    )

    assert result["name"] == "orbits"
    assert result["inverse_name"] == "orbited_by"
    assert result["is_inverse"] is False
    assert result["is_symmetric"] is False


def test_retrieve_inverse_relationship(test_db):

    initialize_relationship_types(test_db)

    canonical = get_relationship_type(
        "orbits",
        test_db
    )

    inverse = get_relationship_type(
        "orbited_by",
        test_db
    )

    assert inverse["name"] == "orbits"
    assert inverse["is_inverse"] is True

    assert (
        canonical["relationship_type_id"]
        == inverse["relationship_type_id"]
    )


def test_retrieve_symmetric_relationship(test_db):

    initialize_relationship_types(test_db)

    result = get_relationship_type(
        "interacts_with",
        test_db
    )

    assert result["is_symmetric"] is True
    assert result["is_inverse"] is False


def test_unknown_relationship(test_db):

    assert get_relationship_type(
        "unknown_relationship",
        test_db
    ) is None


@pytest.mark.parametrize(
    "name,inverse_name",
    [
        ("orbits", "different_inverse"),
        ("orbited_by", "different_inverse"),
        ("different_name", "orbits"),
        ("different_name", "orbited_by")
    ]
)
def test_relationship_name_conflicts(
    test_db,
    name,
    inverse_name
):

    initialize_relationship_types(test_db)

    with pytest.raises(ValueError):

        add_relationship_type(
            name,
            "Conflicting definition.",
            inverse_name,
            database_path=test_db
        )


# --------------------------------------------------
# Registry initialization
# --------------------------------------------------

def test_empty_registry(test_db):

    assert get_all_relationship_types(test_db) == []


def test_initialize_default_relationship_types(test_db):

    created = initialize_relationship_types(test_db)

    assert created == 12

    assert len(
        get_all_relationship_types(test_db)
    ) == len(DEFAULT_RELATIONSHIP_TYPES)


def test_initialization_is_idempotent(test_db):

    first = initialize_relationship_types(test_db)

    second = initialize_relationship_types(test_db)

    assert first == 12
    assert second == 0

    assert len(
        get_all_relationship_types(test_db)
    ) == 12


def test_initialization_preserves_identifiers(test_db):

    initialize_relationship_types(test_db)

    before = get_all_relationship_types(test_db)

    initialize_relationship_types(test_db)

    after = get_all_relationship_types(test_db)

    assert before == after


def test_symmetric_relationship_count(test_db):

    initialize_relationship_types(test_db)

    relationships = get_all_relationship_types(test_db)

    symmetric = [
        row for row in relationships
        if row["is_symmetric"]
    ]

    assert len(symmetric) == 3


def test_relationships_are_sorted(test_db):

    initialize_relationship_types(test_db)

    relationships = get_all_relationship_types(test_db)

    names = [
        row["name"] for row in relationships
    ]

    assert names == sorted(names)


def test_initialization_preserves_custom_types(test_db):

    add_relationship_type(
        "illuminates",
        "An entity illuminates another entity.",
        "illuminated_by",
        database_path=test_db
    )

    assert initialize_relationship_types(test_db) == 12

    assert len(
        get_all_relationship_types(test_db)
    ) == 13


def test_initialization_with_existing_default(test_db):

    add_relationship_type(
        *DEFAULT_RELATIONSHIP_TYPES[0],
        database_path=test_db
    )

    assert initialize_relationship_types(test_db) == 11

    assert len(
        get_all_relationship_types(test_db)
    ) == 12


def test_initialization_conflict_rolls_back(test_db):

    add_relationship_type(
        "remnant_of",
        "Incompatible scientific definition.",
        "produced_remnant",
        database_path=test_db
    )

    before = get_all_relationship_types(test_db)

    with pytest.raises(ValueError):

        initialize_relationship_types(test_db)

    after = get_all_relationship_types(test_db)

    assert before == after
    assert len(after) == 1


def test_initialization_database_integrity(test_db):

    initialize_relationship_types(test_db)

    with get_connection(test_db) as connection:

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    assert integrity == "ok"
    assert violations == []
