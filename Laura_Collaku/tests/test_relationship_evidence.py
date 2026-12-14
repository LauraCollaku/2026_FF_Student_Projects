
"""Tests for scientific relationship evidence management."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.relationships import (
    initialize_relationship_types,
    add_object_relationship,
    validate_evidence_role,
    validate_relationship_id,
    validate_required_text,
    validate_optional_text,
    add_relationship_evidence,
    get_relationship_evidence,
    get_relationship_evidence_summary,
    get_object_relationships
)


@pytest.fixture
def test_db(tmp_path):
    """Create an isolated database with a sample relationship."""

    database_path = tmp_path / "test.db"

    initialize_database(database_path)
    apply_migrations(database_path)
    initialize_relationship_types(database_path)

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
            [
                (1, "Earth", "Planet"),
                (2, "Sun", "Star"),
                (3, "Moon", "Natural satellite")
            ]
        )

    relationship_id = add_object_relationship(
        1,
        "orbits",
        2,
        database_path=database_path
    )

    return database_path, relationship_id


# --------------------------------------------------
# Evidence role validation
# --------------------------------------------------

@pytest.mark.parametrize(
    "role",
    ["supporting", "contradicting", "neutral"]
)
def test_valid_evidence_roles(role):

    assert validate_evidence_role(role) == role


@pytest.mark.parametrize(
    "role",
    ["", None, 123, True, "unknown", "SUPPORTING"]
)
def test_invalid_evidence_roles(role):

    with pytest.raises(ValueError):

        validate_evidence_role(role)


# --------------------------------------------------
# Relationship identifier validation
# --------------------------------------------------

def test_valid_relationship_id():

    assert validate_relationship_id(1) == 1


@pytest.mark.parametrize(
    "relationship_id",
    [0, -1, True, False, None, "1", 1.5]
)
def test_invalid_relationship_ids(relationship_id):

    with pytest.raises(ValueError):

        validate_relationship_id(relationship_id)


# --------------------------------------------------
# Text validation
# --------------------------------------------------

def test_required_text_normalization():

    assert validate_required_text(
        "  Scientific publication  ",
        "Source"
    ) == "Scientific publication"


@pytest.mark.parametrize(
    "value",
    ["", " ", None, 123, True]
)
def test_invalid_required_text(value):

    with pytest.raises(ValueError):

        validate_required_text(value, "Source")


@pytest.mark.parametrize(
    "value",
    [None, "", "   "]
)
def test_empty_optional_text(value):

    assert validate_optional_text(
        value,
        "Source URL"
    ) is None


def test_optional_text_normalization():

    assert validate_optional_text(
        "  Example reference  ",
        "Reference"
    ) == "Example reference"


@pytest.mark.parametrize(
    "value",
    [123, True, []]
)
def test_invalid_optional_text(value):

    with pytest.raises(ValueError):

        validate_optional_text(value, "Reference")


# --------------------------------------------------
# Evidence creation
# --------------------------------------------------

def test_add_evidence(test_db):

    database_path, relationship_id = test_db

    evidence_id = add_relationship_evidence(
        relationship_id,
        "Test publication",
        "Test observational evidence.",
        evidence_role="supporting",
        database_path=database_path
    )

    assert isinstance(evidence_id, int)
    assert evidence_id > 0


def test_complete_evidence_record(test_db):

    database_path, relationship_id = test_db

    evidence_id = add_relationship_evidence(
        relationship_id,
        "Test archive",
        "Test measurement.",
        evidence_role="supporting",
        source_url="https://example.org/reference",
        bibcode="TEST_BIBCODE",
        database_path=database_path
    )

    result = get_relationship_evidence(
        relationship_id,
        database_path=database_path
    )[0]

    assert result["evidence_id"] == evidence_id
    assert result["relationship_id"] == relationship_id
    assert result["source_name"] == "Test archive"
    assert result["evidence_description"] == "Test measurement."
    assert result["evidence_role"] == "supporting"

    assert result["source_url"] == (
        "https://example.org/reference"
    )

    assert result["bibcode"] == "TEST_BIBCODE"
    assert result["retrieved_at"] is not None


def test_default_evidence_role(test_db):

    database_path, relationship_id = test_db

    add_relationship_evidence(
        relationship_id,
        "Test source",
        "Relevant information.",
        database_path=database_path
    )

    result = get_relationship_evidence(
        relationship_id,
        database_path=database_path
    )[0]

    assert result["evidence_role"] == "neutral"


def test_optional_evidence_fields(test_db):

    database_path, relationship_id = test_db

    add_relationship_evidence(
        relationship_id,
        "Test source",
        "Test evidence.",
        database_path=database_path
    )

    result = get_relationship_evidence(
        relationship_id,
        database_path=database_path
    )[0]

    assert result["source_url"] is None
    assert result["bibcode"] is None


def test_evidence_for_nonexistent_relationship(test_db):

    database_path, _ = test_db

    with pytest.raises(ValueError):

        add_relationship_evidence(
            999,
            "Test source",
            "Test evidence.",
            database_path=database_path
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("source_name", ""),
        ("source_name", None),
        ("evidence_description", ""),
        ("evidence_description", None),
        ("evidence_role", "unknown"),
        ("source_url", 123),
        ("bibcode", 123)
    ]
)
def test_invalid_evidence_fields(test_db, field, value):

    database_path, relationship_id = test_db

    arguments = {
        "relationship_id": relationship_id,
        "source_name": "Test source",
        "evidence_description": "Test evidence.",
        "database_path": database_path
    }

    arguments[field] = value

    with pytest.raises(ValueError):

        add_relationship_evidence(**arguments)

    assert get_relationship_evidence(
        relationship_id,
        database_path=database_path
    ) == []


# --------------------------------------------------
# Evidence deduplication
# --------------------------------------------------

def test_duplicate_evidence(test_db):

    database_path, relationship_id = test_db

    arguments = {
        "relationship_id": relationship_id,
        "source_name": "Test source",
        "evidence_description": "Test evidence.",
        "evidence_role": "supporting",
        "database_path": database_path
    }

    first = add_relationship_evidence(**arguments)
    second = add_relationship_evidence(**arguments)

    assert first == second

    assert len(
        get_relationship_evidence(
            relationship_id,
            database_path=database_path
        )
    ) == 1


def test_duplicate_evidence_with_references(test_db):

    database_path, relationship_id = test_db

    arguments = {
        "relationship_id": relationship_id,
        "source_name": "Test publication",
        "evidence_description": "Test measurement.",
        "source_url": "https://example.org/reference",
        "bibcode": "TEST_BIBCODE",
        "database_path": database_path
    }

    first = add_relationship_evidence(**arguments)
    second = add_relationship_evidence(**arguments)

    assert first == second


def test_distinct_evidence_descriptions(test_db):

    database_path, relationship_id = test_db

    first = add_relationship_evidence(
        relationship_id,
        "Test publication",
        "First measurement.",
        database_path=database_path
    )

    second = add_relationship_evidence(
        relationship_id,
        "Test publication",
        "Second measurement.",
        database_path=database_path
    )

    assert first != second


def test_normalized_evidence_deduplication(test_db):

    database_path, relationship_id = test_db

    first = add_relationship_evidence(
        relationship_id,
        "Test source",
        "Test evidence.",
        database_path=database_path
    )

    second = add_relationship_evidence(
        relationship_id,
        "  Test source  ",
        "  Test evidence.  ",
        source_url=" ",
        bibcode=" ",
        database_path=database_path
    )

    assert first == second


# --------------------------------------------------
# Evidence retrieval
# --------------------------------------------------

def test_empty_evidence(test_db):

    database_path, relationship_id = test_db

    assert get_relationship_evidence(
        relationship_id,
        database_path=database_path
    ) == []


@pytest.mark.parametrize(
    "role",
    ["supporting", "contradicting", "neutral"]
)
def test_evidence_role_filtering(test_db, role):

    database_path, relationship_id = test_db

    for evidence_role in (
        "supporting",
        "contradicting",
        "neutral"
    ):

        add_relationship_evidence(
            relationship_id,
            "Test source",
            f"Test {evidence_role} evidence.",
            evidence_role=evidence_role,
            database_path=database_path
        )

    result = get_relationship_evidence(
        relationship_id,
        evidence_role=role,
        database_path=database_path
    )

    assert len(result) == 1
    assert result[0]["evidence_role"] == role


def test_retrieve_nonexistent_relationship(test_db):

    database_path, _ = test_db

    with pytest.raises(ValueError):

        get_relationship_evidence(
            999,
            database_path=database_path
        )


def test_invalid_evidence_filter(test_db):

    database_path, relationship_id = test_db

    with pytest.raises(ValueError):

        get_relationship_evidence(
            relationship_id,
            evidence_role="invalid",
            database_path=database_path
        )


def test_evidence_isolation(test_db):

    database_path, relationship_id = test_db

    second_relationship = add_object_relationship(
        1,
        "has_satellite",
        3,
        database_path=database_path
    )

    add_relationship_evidence(
        relationship_id,
        "Test source",
        "First relationship evidence.",
        database_path=database_path
    )

    add_relationship_evidence(
        second_relationship,
        "Test source",
        "Second relationship evidence.",
        database_path=database_path
    )

    result = get_relationship_evidence(
        relationship_id,
        database_path=database_path
    )

    assert len(result) == 1

    assert result[0]["evidence_description"] == (
        "First relationship evidence."
    )


# --------------------------------------------------
# Evidence summaries
# --------------------------------------------------

def test_empty_evidence_summary(test_db):

    database_path, relationship_id = test_db

    summary = get_relationship_evidence_summary(
        relationship_id,
        database_path=database_path
    )

    assert summary == {
        "relationship_id": relationship_id,
        "supporting": 0,
        "contradicting": 0,
        "neutral": 0,
        "total": 0
    }


def test_complete_evidence_summary(test_db):

    database_path, relationship_id = test_db

    roles = (
        "supporting",
        "supporting",
        "supporting",
        "contradicting",
        "neutral",
        "neutral"
    )

    for index, role in enumerate(roles):

        add_relationship_evidence(
            relationship_id,
            "Test publication",
            f"Test evidence {index}.",
            evidence_role=role,
            database_path=database_path
        )

    summary = get_relationship_evidence_summary(
        relationship_id,
        database_path=database_path
    )

    assert summary["supporting"] == 3
    assert summary["contradicting"] == 1
    assert summary["neutral"] == 2
    assert summary["total"] == 6


def test_summary_excludes_duplicate_evidence(test_db):

    database_path, relationship_id = test_db

    for _ in range(3):

        add_relationship_evidence(
            relationship_id,
            "Test source",
            "Repeated evidence.",
            evidence_role="supporting",
            database_path=database_path
        )

    summary = get_relationship_evidence_summary(
        relationship_id,
        database_path=database_path
    )

    assert summary["supporting"] == 1
    assert summary["total"] == 1


def test_summary_nonexistent_relationship(test_db):

    database_path, _ = test_db

    with pytest.raises(ValueError):

        get_relationship_evidence_summary(
            999,
            database_path=database_path
        )


# --------------------------------------------------
# Scientific status independence
# --------------------------------------------------

def test_evidence_does_not_change_status(test_db):

    database_path, relationship_id = test_db

    add_relationship_evidence(
        relationship_id,
        "Test publication",
        "Supporting measurement.",
        evidence_role="supporting",
        database_path=database_path
    )

    relationship = get_object_relationships(
        1,
        database_path=database_path
    )[0]

    assert relationship["scientific_status"] == (
        "unverified"
    )


# --------------------------------------------------
# Database integrity
# --------------------------------------------------

def test_evidence_cascade_deletion(test_db):

    database_path, relationship_id = test_db

    add_relationship_evidence(
        relationship_id,
        "Test source",
        "Test evidence.",
        database_path=database_path
    )

    with get_connection(database_path) as connection:

        connection.execute(
            """
            DELETE FROM object_relationships
            WHERE relationship_id = ?
            """,
            (relationship_id,)
        )

        count = connection.execute(
            "SELECT COUNT(*) FROM relationship_evidence"
        ).fetchone()[0]

    assert count == 0


def test_evidence_database_integrity(test_db):

    database_path, relationship_id = test_db

    add_relationship_evidence(
        relationship_id,
        "Test source",
        "Test evidence.",
        database_path=database_path
    )

    with get_connection(database_path) as connection:

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    assert integrity == "ok"
    assert violations == []
