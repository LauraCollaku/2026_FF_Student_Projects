"""Tests for scientific entity-kind resolution and synchronization."""

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection,
    add_object
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.taxonomy_initializer import (
    initialize_scientific_taxonomy
)

from src.cosmic_discovery.classification_engine import (
    propose_classification,
    add_classification_evidence,
    assess_classification
)

from src.cosmic_discovery.entity_kind import (
    resolve_entity_kind,
    get_classification_entity_kinds,
    get_entity_kind_root_ids
)


@pytest.fixture
def test_db(tmp_path):

    db = tmp_path / "entity_kind.db"

    initialize_database(db)

    apply_migrations(db)

    initialize_scientific_taxonomy(
        database_path=db
    )

    return db


@pytest.fixture
def object_id(test_db):

    return add_object(
        "Synthetic astronomical entity",
        "Unclassified",
        database_path=test_db
    )


def classification_id(test_db, name):

    with get_connection(test_db) as connection:

        row = connection.execute(
            """
            SELECT classification_id
            FROM classifications
            WHERE classification_name = ?
            """,
            (name,)
        ).fetchone()

        assert row is not None

        return row["classification_id"]


def support_classification(test_db, object_id, name):

    claim_id = propose_classification(
        object_id,
        classification_id(test_db, name),
        database_path=test_db
    )

    evidence_id = add_classification_evidence(
        claim_id,
        source_name="Synthetic test source",
        evidence_description=f"Evidence for {name}.",
        evidence_role="supporting",
        database_path=test_db
    )

    assess_classification(
        claim_id,
        new_status="supported",
        assessment_reason=f"Assessment of {name}.",
        assessed_by="Automated test",
        evidence_ids=[evidence_id],
        database_path=test_db
    )

    return claim_id, evidence_id


def assert_resolution(
    test_db,
    object_id,
    kind,
    status,
    candidates
):

    with get_connection(test_db) as connection:

        result = resolve_entity_kind(
            connection,
            object_id
        )

        assert result == {
            "entity_kind": kind,
            "resolution_status": status,
            "candidate_kinds": candidates
        }

        stored = connection.execute(
            """
            SELECT entity_kind, entity_kind_status
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        assert tuple(stored) == (kind, status)


def test_all_fundamental_roots_exist(test_db):

    with get_connection(test_db) as connection:

        roots = get_entity_kind_root_ids(connection)

        assert len(roots) == 5

        assert set(roots.values()) == {
            "object",
            "system",
            "structure",
            "event",
            "phenomenon"
        }


@pytest.mark.parametrize(
    "name,expected",
    [
        ("Astronomical object", {"object"}),
        ("Astronomical system", {"system"}),
        ("Astronomical structure", {"structure"}),
        ("Astronomical event", {"event"}),
        ("Astrophysical phenomenon", {"phenomenon"}),
        ("Galaxy", {"system"}),
        ("Spiral galaxy", {"system"}),
        ("Barred spiral galaxy", {"system"}),
        ("Star", {"object"}),
        ("Red dwarf", {"object"}),
        ("White dwarf", {"object"}),
        ("Compact object", {"object"}),
        ("H II region", {"structure"}),
        ("Electromagnetic source", set()),
        ("Variable source", set()),
        ("Astronomical entity", set())
    ]
)
def test_taxonomy_inheritance(
    test_db,
    name,
    expected
):

    concept_id = classification_id(test_db, name)

    with get_connection(test_db) as connection:

        assert get_classification_entity_kinds(
            connection,
            concept_id
        ) == expected


@pytest.mark.parametrize(
    "name,kind",
    [
        ("Galaxy", "system"),
        ("Star", "object"),
        ("H II region", "structure"),
        ("Astronomical event", "event"),
        ("Astrophysical phenomenon", "phenomenon")
    ]
)
def test_automatic_kind_synchronization(
    test_db,
    object_id,
    name,
    kind
):

    support_classification(
        test_db,
        object_id,
        name
    )

    assert_resolution(
        test_db,
        object_id,
        kind,
        "resolved",
        [kind]
    )


def test_new_entity_is_unresolved(
    test_db,
    object_id
):

    assert_resolution(
        test_db,
        object_id,
        None,
        "unresolved",
        []
    )


def test_observational_classification_is_unresolved(
    test_db,
    object_id
):

    support_classification(
        test_db,
        object_id,
        "Electromagnetic source"
    )

    assert_resolution(
        test_db,
        object_id,
        None,
        "unresolved",
        []
    )


def test_compatible_classifications(
    test_db,
    object_id
):

    for name in [
        "Galaxy",
        "Spiral galaxy",
        "Electromagnetic source"
    ]:

        support_classification(
            test_db,
            object_id,
            name
        )

    assert_resolution(
        test_db,
        object_id,
        "system",
        "resolved",
        ["system"]
    )


def test_multiple_inheritance_same_kind(
    test_db,
    object_id
):

    for name in ["White dwarf", "Compact object"]:

        support_classification(
            test_db,
            object_id,
            name
        )

    assert_resolution(
        test_db,
        object_id,
        "object",
        "resolved",
        ["object"]
    )


@pytest.mark.parametrize(
    "names",
    [
        ["Galaxy", "Black hole"],
        ["Black hole", "Galaxy"]
    ]
)
def test_conflicting_entity_kinds(
    test_db,
    object_id,
    names
):

    for name in names:

        support_classification(
            test_db,
            object_id,
            name
        )

    assert_resolution(
        test_db,
        object_id,
        None,
        "ambiguous",
        ["object", "system"]
    )


def test_reassessment_removes_resolved_kind(
    test_db,
    object_id
):

    claim_id, supporting_id = support_classification(
        test_db,
        object_id,
        "Galaxy"
    )

    assert_resolution(
        test_db,
        object_id,
        "system",
        "resolved",
        ["system"]
    )

    contradicting_id = add_classification_evidence(
        claim_id,
        source_name="Synthetic opposing source",
        evidence_description="Evidence against galaxy identity.",
        evidence_role="contradicting",
        database_path=test_db
    )

    # New evidence alone must not change accepted identity.

    assert_resolution(
        test_db,
        object_id,
        "system",
        "resolved",
        ["system"]
    )

    assess_classification(
        claim_id,
        new_status="rejected",
        assessment_reason="Galaxy identity rejected.",
        assessed_by="Automated test",
        evidence_ids=[
            supporting_id,
            contradicting_id
        ],
        database_path=test_db
    )

    assert_resolution(
        test_db,
        object_id,
        None,
        "unresolved",
        []
    )


def test_reassessment_resolves_ambiguity(
    test_db,
    object_id
):

    support_classification(
        test_db,
        object_id,
        "Galaxy"
    )

    claim_id, supporting_id = support_classification(
        test_db,
        object_id,
        "Black hole"
    )

    assert_resolution(
        test_db,
        object_id,
        None,
        "ambiguous",
        ["object", "system"]
    )

    contradicting_id = add_classification_evidence(
        claim_id,
        source_name="Synthetic opposing source",
        evidence_description="Black hole identity rejected.",
        evidence_role="contradicting",
        database_path=test_db
    )

    assess_classification(
        claim_id,
        new_status="rejected",
        assessment_reason="Conflicting identity rejected.",
        assessed_by="Automated test",
        evidence_ids=[
            supporting_id,
            contradicting_id
        ],
        database_path=test_db
    )

    assert_resolution(
        test_db,
        object_id,
        "system",
        "resolved",
        ["system"]
    )


@pytest.mark.parametrize(
    "invalid_id",
    [
        None,
        True,
        False,
        0,
        -1,
        1.5,
        "1",
        [],
        {}
    ]
)
def test_invalid_object_ids(test_db, invalid_id):

    with get_connection(test_db) as connection:

        with pytest.raises(ValueError):

            resolve_entity_kind(
                connection,
                invalid_id
            )


def test_nonexistent_object(test_db):

    with get_connection(test_db) as connection:

        with pytest.raises(ValueError):

            resolve_entity_kind(
                connection,
                999999
            )


def test_database_integrity(test_db, object_id):

    support_classification(
        test_db,
        object_id,
        "Galaxy"
    )

    with get_connection(test_db) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
