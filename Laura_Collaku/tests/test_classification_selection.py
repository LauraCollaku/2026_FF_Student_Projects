"""Tests for scientific classification selection and synchronization."""

import sqlite3

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    add_object,
    get_connection
)

from src.cosmic_discovery.schema import apply_migrations

from src.cosmic_discovery.taxonomy_initializer import (
    initialize_scientific_taxonomy
)

from src.cosmic_discovery.classification_engine import (
    propose_classification,
    add_classification_evidence,
    assess_classification,
    get_classification_claim,
    select_primary_classification,
    clear_primary_classification_preference,
    get_primary_classification_preference
)

from src.cosmic_discovery.classification_selection import (
    get_supported_classifications,
    get_primary_candidates,
    determine_primary_classification,
    synchronize_accepted_classifications
)


# ============================================================
# FIXTURES
# ============================================================


@pytest.fixture
def test_db(tmp_path):

    db = tmp_path / "classification_selection_test.db"

    initialize_database(db)
    apply_migrations(db)
    initialize_scientific_taxonomy(db)

    return db


@pytest.fixture
def object_id(test_db):

    return add_object(
        "Synthetic astronomical entity",
        "Unclassified",
        database_path=test_db
    )


@pytest.fixture
def classification_ids(test_db):

    with get_connection(test_db) as connection:

        rows = connection.execute(
            """
            SELECT classification_id, classification_name
            FROM classifications
            """
        ).fetchall()

        return {
            row["classification_name"]:
            row["classification_id"]
            for row in rows
        }


@pytest.fixture
def support(test_db, object_id, classification_ids):

    def create_supported_claim(name):

        claim_id = propose_classification(
            object_id,
            classification_ids[name],
            database_path=test_db
        )

        evidence_id = add_classification_evidence(
            claim_id,
            source_name="Synthetic observation",
            evidence_description=f"Test evidence for {name}.",
            evidence_role="supporting",
            database_path=test_db
        )

        assess_classification(
            claim_id,
            "supported",
            "Synthetic scientific assessment.",
            "Test assessor",
            evidence_ids=[evidence_id],
            database_path=test_db
        )

        return claim_id, evidence_id

    return create_supported_claim


# ============================================================
# TEST HELPERS
# ============================================================


def get_assignments(db, object_id):

    with get_connection(db) as connection:

        rows = connection.execute(
            """
            SELECT
                classification.classification_name,
                assignment.is_primary

            FROM object_classifications AS assignment

            JOIN classifications AS classification

                ON classification.classification_id
                = assignment.classification_id

            WHERE assignment.object_id = ?

            ORDER BY classification.classification_name
            """,
            (object_id,)
        ).fetchall()

        return {
            row["classification_name"]:
            bool(row["is_primary"])
            for row in rows
        }


def get_object_type(db, object_id):

    with get_connection(db) as connection:

        return connection.execute(
            """
            SELECT object_type
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()["object_type"]


def get_selection(db, object_id):

    with get_connection(db) as connection:

        return determine_primary_classification(
            connection,
            object_id
        )


def select_explicitly(db, object_id, classification_id):

    return select_primary_classification(
        object_id,
        classification_id,
        "Synthetic scientific preference.",
        "Test assessor",
        database_path=db
    )


# ============================================================
# AUTOMATIC PRIMARY SELECTION
# ============================================================


def test_no_supported_classifications(
    test_db,
    object_id
):

    result = get_selection(test_db, object_id)

    assert result["classification_id"] is None
    assert result["selection_method"] == "unclassified"
    assert result["selection_required"] is False
    assert result["candidates"] == []


@pytest.mark.parametrize(
    "name",
    [
        "Galaxy",
        "Neutron star",
        "Black hole",
        "Planet",
        "Nebula",
        "X-ray source"
    ]
)
def test_single_supported_classification(
    test_db,
    object_id,
    classification_ids,
    support,
    name
):

    support(name)

    result = get_selection(test_db, object_id)

    assert result["classification_id"] == classification_ids[name]
    assert result["selection_method"] == "automatic"
    assert result["selection_required"] is False

    assert get_assignments(test_db, object_id) == {
        name: True
    }

    assert get_object_type(test_db, object_id) == name


@pytest.mark.parametrize(
    "ancestor,descendant",
    [
        ("Galaxy", "Spiral galaxy"),
        ("Spiral galaxy", "Barred spiral galaxy"),
        ("Star", "Red dwarf"),
        ("Compact object", "Neutron star"),
        ("Neutron star", "Magnetar"),
        ("Black hole", "Supermassive black hole"),
        ("Planet", "Gas giant"),
        ("Nebula", "Planetary nebula")
    ]
)
@pytest.mark.parametrize("reverse_order", [False, True])
def test_specific_classification_takes_precedence(
    test_db,
    object_id,
    classification_ids,
    support,
    ancestor,
    descendant,
    reverse_order
):

    names = [ancestor, descendant]

    if reverse_order:
        names.reverse()

    for name in names:
        support(name)

    result = get_selection(test_db, object_id)

    assert result["classification_id"] == (
        classification_ids[descendant]
    )

    assert get_assignments(test_db, object_id) == {
        ancestor: False,
        descendant: True
    }

    assert get_object_type(test_db, object_id) == descendant


def test_multiple_inheritance(
    test_db,
    object_id,
    support
):

    for name in (
        "Stellar object",
        "Stellar remnant",
        "Compact object",
        "Neutron star",
        "Magnetar"
    ):

        support(name)

    assignments = get_assignments(test_db, object_id)

    assert len(assignments) == 5

    assert [
        name
        for name, primary in assignments.items()
        if primary
    ] == ["Magnetar"]


def test_observational_descendant_can_be_primary(
    test_db,
    object_id,
    support
):

    support("Neutron star")
    support("Pulsar")

    assert get_object_type(
        test_db,
        object_id
    ) == "Pulsar"


@pytest.mark.parametrize(
    "physical,observational",
    [
        ("Galaxy", "Radio source"),
        ("Neutron star", "X-ray source"),
        ("Star", "Infrared source"),
        ("Black hole", "Gamma-ray source")
    ]
)
def test_physical_identity_preference(
    test_db,
    object_id,
    support,
    physical,
    observational
):

    support(physical)
    support(observational)

    assert get_assignments(test_db, object_id) == {
        physical: True,
        observational: False
    }


# ============================================================
# AMBIGUOUS CLASSIFICATIONS
# ============================================================


def test_ambiguous_physical_classifications(
    test_db,
    object_id,
    support
):

    support("Galaxy")
    support("Spiral galaxy")
    support("Dwarf galaxy")

    result = get_selection(test_db, object_id)

    assert result["classification_id"] is None
    assert result["selection_method"] == "ambiguous"
    assert result["selection_required"] is True

    assert {
        row["classification_name"]
        for row in result["candidates"]
    } == {
        "Spiral galaxy",
        "Dwarf galaxy"
    }

    assert get_assignments(test_db, object_id) == {
        "Galaxy": False,
        "Spiral galaxy": False,
        "Dwarf galaxy": False
    }

    assert get_object_type(
        test_db,
        object_id
    ) == "Classification pending"


def test_ambiguous_observational_classifications(
    test_db,
    object_id,
    support
):

    support("Radio source")
    support("X-ray source")

    result = get_selection(test_db, object_id)

    assert result["selection_required"] is True
    assert result["classification_id"] is None


# ============================================================
# SCIENTIFIC STATUS SYNCHRONIZATION
# ============================================================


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
def test_only_supported_claims_are_accepted(
    test_db,
    object_id,
    classification_ids,
    status
):

    claim_id = propose_classification(
        object_id,
        classification_ids["Galaxy"],
        database_path=test_db
    )

    evidence = {}

    for role in ("supporting", "contradicting"):

        evidence[role] = add_classification_evidence(
            claim_id,
            source_name="Synthetic source",
            evidence_description=f"Test {role} evidence.",
            evidence_role=role,
            database_path=test_db
        )

    roles = {
        "unverified": [],
        "candidate": ["supporting", "contradicting"],
        "supported": ["supporting", "contradicting"],
        "disputed": ["supporting", "contradicting"],
        "rejected": ["supporting", "contradicting"]
    }

    assess_classification(
        claim_id,
        status,
        "Synthetic scientific assessment.",
        "Test assessor",
        evidence_ids=[
            evidence[role]
            for role in roles[status]
        ],
        database_path=test_db
    )

    if status == "supported":

        assert get_assignments(test_db, object_id) == {
            "Galaxy": True
        }

    else:

        assert get_assignments(test_db, object_id) == {}

        assert get_object_type(
            test_db,
            object_id
        ) == "Unclassified"


@pytest.mark.parametrize(
    "new_status",
    ["unverified", "candidate", "disputed", "rejected"]
)
def test_unsupported_assignment_is_removed(
    test_db,
    object_id,
    support,
    new_status
):

    claim_id, supporting_id = support("Galaxy")

    contradiction_id = add_classification_evidence(
        claim_id,
        source_name="Synthetic conflicting observation",
        evidence_description="Synthetic contradiction.",
        evidence_role="contradicting",
        database_path=test_db
    )

    assess_classification(
        claim_id,
        new_status,
        "Synthetic reassessment.",
        "Test assessor",
        evidence_ids=[
            supporting_id,
            contradiction_id
        ],
        database_path=test_db
    )

    assert get_assignments(test_db, object_id) == {}

    assert get_object_type(
        test_db,
        object_id
    ) == "Unclassified"


def test_review_does_not_remove_supported_assignment(
    test_db,
    object_id,
    support
):

    claim_id, _ = support("Galaxy")

    add_classification_evidence(
        claim_id,
        source_name="Synthetic contradiction",
        evidence_description="Contradictory observation.",
        evidence_role="contradicting",
        database_path=test_db
    )

    claim = get_classification_claim(
        claim_id,
        database_path=test_db
    )

    assert claim["review_required"] is True
    assert claim["scientific_status"] == "supported"

    assert get_assignments(test_db, object_id) == {
        "Galaxy": True
    }


def test_rejected_descendant_restores_ancestor(
    test_db,
    object_id,
    support
):

    support("Galaxy")

    claim_id, supporting_id = support("Spiral galaxy")

    contradiction_id = add_classification_evidence(
        claim_id,
        source_name="Synthetic contradiction",
        evidence_description="Contradictory observation.",
        evidence_role="contradicting",
        database_path=test_db
    )

    assess_classification(
        claim_id,
        "rejected",
        "Synthetic reassessment.",
        "Test assessor",
        evidence_ids=[
            supporting_id,
            contradiction_id
        ],
        database_path=test_db
    )

    assert get_assignments(test_db, object_id) == {
        "Galaxy": True
    }


# ============================================================
# EXPLICIT PRIMARY PREFERENCES
# ============================================================


@pytest.mark.parametrize(
    "name",
    ["Spiral galaxy", "Dwarf galaxy"]
)
def test_explicit_primary_selection(
    test_db,
    object_id,
    classification_ids,
    support,
    name
):

    support("Spiral galaxy")
    support("Dwarf galaxy")

    result = select_explicitly(
        test_db,
        object_id,
        classification_ids[name]
    )

    assert result["selection_method"] == "explicit"

    assert result["primary_classification_id"] == (
        classification_ids[name]
    )

    preference = get_primary_classification_preference(
        object_id,
        database_path=test_db
    )

    assert preference["classification_name"] == name

    assert preference["selected_by"] == "Test assessor"

    assert preference["selection_reason"] == (
        "Synthetic scientific preference."
    )

    assert preference["selected_at"]

    assert get_object_type(test_db, object_id) == name


def test_explicit_preference_is_preserved(
    test_db,
    object_id,
    classification_ids,
    support
):

    support("Spiral galaxy")
    support("Dwarf galaxy")

    select_explicitly(
        test_db,
        object_id,
        classification_ids["Spiral galaxy"]
    )

    original = get_primary_classification_preference(
        object_id,
        database_path=test_db
    )

    support("X-ray source")

    assert get_primary_classification_preference(
        object_id,
        database_path=test_db
    ) == original

    assert get_object_type(
        test_db,
        object_id
    ) == "Spiral galaxy"


def test_explicit_preference_can_be_replaced(
    test_db,
    object_id,
    classification_ids,
    support
):

    support("Spiral galaxy")
    support("Dwarf galaxy")

    for name in ("Spiral galaxy", "Dwarf galaxy"):

        select_explicitly(
            test_db,
            object_id,
            classification_ids[name]
        )

    preference = get_primary_classification_preference(
        object_id,
        database_path=test_db
    )

    assert preference["classification_name"] == "Dwarf galaxy"

    assert get_object_type(
        test_db,
        object_id
    ) == "Dwarf galaxy"


def test_clear_preference_restores_ambiguity(
    test_db,
    object_id,
    classification_ids,
    support
):

    support("Spiral galaxy")
    support("Dwarf galaxy")

    select_explicitly(
        test_db,
        object_id,
        classification_ids["Spiral galaxy"]
    )

    result = clear_primary_classification_preference(
        object_id,
        database_path=test_db
    )

    assert result["selection_required"] is True

    assert get_primary_classification_preference(
        object_id,
        database_path=test_db
    ) is None

    assert get_object_type(
        test_db,
        object_id
    ) == "Classification pending"


def test_clear_preference_restores_automatic_selection(
    test_db,
    object_id,
    classification_ids,
    support
):

    support("Galaxy")

    select_explicitly(
        test_db,
        object_id,
        classification_ids["Galaxy"]
    )

    result = clear_primary_classification_preference(
        object_id,
        database_path=test_db
    )

    assert result["selection_method"] == "automatic"

    assert get_object_type(
        test_db,
        object_id
    ) == "Galaxy"


def test_superseded_preference_is_removed(
    test_db,
    object_id,
    classification_ids,
    support
):

    support("Galaxy")

    select_explicitly(
        test_db,
        object_id,
        classification_ids["Galaxy"]
    )

    support("Spiral galaxy")

    assert get_primary_classification_preference(
        object_id,
        database_path=test_db
    ) is None

    assert get_object_type(
        test_db,
        object_id
    ) == "Spiral galaxy"


def test_rejected_preference_is_removed(
    test_db,
    object_id,
    classification_ids,
    support
):

    support("Dwarf galaxy")

    claim_id, supporting_id = support("Spiral galaxy")

    select_explicitly(
        test_db,
        object_id,
        classification_ids["Spiral galaxy"]
    )

    contradiction_id = add_classification_evidence(
        claim_id,
        source_name="Synthetic contradiction",
        evidence_description="Contradictory observation.",
        evidence_role="contradicting",
        database_path=test_db
    )

    assess_classification(
        claim_id,
        "rejected",
        "Synthetic reassessment.",
        "Test assessor",
        evidence_ids=[
            supporting_id,
            contradiction_id
        ],
        database_path=test_db
    )

    assert get_primary_classification_preference(
        object_id,
        database_path=test_db
    ) is None

    assert get_object_type(
        test_db,
        object_id
    ) == "Dwarf galaxy"


# ============================================================
# VALIDATION
# ============================================================


@pytest.mark.parametrize(
    "name",
    ["Galaxy", "X-ray source", "Black hole"]
)
def test_ineligible_primary_selection(
    test_db,
    object_id,
    classification_ids,
    support,
    name
):

    support("Galaxy")
    support("Spiral galaxy")
    support("X-ray source")

    with pytest.raises(ValueError):

        select_explicitly(
            test_db,
            object_id,
            classification_ids[name]
        )

    assert get_primary_classification_preference(
        object_id,
        database_path=test_db
    ) is None

    assert get_object_type(
        test_db,
        object_id
    ) == "Spiral galaxy"


@pytest.mark.parametrize(
    "invalid_id",
    [None, True, False, 0, -1, 1.5, "1", "", []]
)
def test_invalid_object_id(
    test_db,
    classification_ids,
    invalid_id
):

    with pytest.raises(ValueError):

        select_explicitly(
            test_db,
            invalid_id,
            classification_ids["Galaxy"]
        )


@pytest.mark.parametrize(
    "invalid_id",
    [None, True, False, 0, -1, 1.5, "1", "", []]
)
def test_invalid_classification_id(
    test_db,
    object_id,
    invalid_id
):

    with pytest.raises(ValueError):

        select_explicitly(
            test_db,
            object_id,
            invalid_id
        )


@pytest.mark.parametrize(
    "field",
    ["selection_reason", "selected_by"]
)
@pytest.mark.parametrize(
    "invalid_value",
    [None, "", "   ", True, 1, [], {}]
)
def test_invalid_selection_metadata(
    test_db,
    object_id,
    classification_ids,
    support,
    field,
    invalid_value
):

    support("Galaxy")

    parameters = {
        "selection_reason": "Synthetic justification.",
        "selected_by": "Test assessor"
    }

    parameters[field] = invalid_value

    with pytest.raises(ValueError):

        select_primary_classification(
            object_id,
            classification_ids["Galaxy"],
            database_path=test_db,
            **parameters
        )


# ============================================================
# SYNCHRONIZATION INTEGRITY
# ============================================================


def test_synchronization_is_idempotent(
    test_db,
    object_id,
    support
):

    support("Galaxy")
    support("Spiral galaxy")

    before = get_assignments(test_db, object_id)

    with get_connection(test_db) as connection:

        connection.execute("BEGIN IMMEDIATE")

        result = synchronize_accepted_classifications(
            connection,
            object_id
        )

        assert result["inserted_count"] == 0
        assert result["removed_count"] == 0
        assert result["accepted_count"] == 2

    assert get_assignments(test_db, object_id) == before


def test_synchronization_isolated_between_objects(
    test_db,
    object_id,
    classification_ids,
    support
):

    support("Galaxy")

    second_object = add_object(
        "Second synthetic entity",
        "Unclassified",
        database_path=test_db
    )

    claim_id = propose_classification(
        second_object,
        classification_ids["Neutron star"],
        database_path=test_db
    )

    evidence_id = add_classification_evidence(
        claim_id,
        source_name="Synthetic source",
        evidence_description="Synthetic evidence.",
        evidence_role="supporting",
        database_path=test_db
    )

    assess_classification(
        claim_id,
        "supported",
        "Synthetic assessment.",
        "Test assessor",
        evidence_ids=[evidence_id],
        database_path=test_db
    )

    assert get_assignments(test_db, object_id) == {
        "Galaxy": True
    }

    assert get_assignments(test_db, second_object) == {
        "Neutron star": True
    }


def test_explicit_selection_rolls_back_on_failure(
    test_db,
    object_id,
    classification_ids,
    support
):

    support("Spiral galaxy")
    support("Dwarf galaxy")

    before = get_assignments(test_db, object_id)

    with get_connection(test_db) as connection:

        connection.execute(
            """
            CREATE TRIGGER synthetic_selection_failure

            BEFORE UPDATE ON astronomical_objects

            BEGIN

                SELECT RAISE(
                    ABORT,
                    'Synthetic selection failure'
                );

            END
            """
        )

    with pytest.raises(
        sqlite3.IntegrityError,
        match="Synthetic selection failure"
    ):

        select_explicitly(
            test_db,
            object_id,
            classification_ids["Spiral galaxy"]
        )

    assert get_assignments(test_db, object_id) == before

    assert get_primary_classification_preference(
        object_id,
        database_path=test_db
    ) is None

    assert get_object_type(
        test_db,
        object_id
    ) == "Classification pending"


def test_database_integrity(
    test_db,
    object_id,
    classification_ids,
    support
):

    support("Galaxy")
    support("Spiral galaxy")
    support("Dwarf galaxy")

    select_explicitly(
        test_db,
        object_id,
        classification_ids["Spiral galaxy"]
    )

    with get_connection(test_db) as connection:

        assert connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0] == "ok"

        assert not connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()
def test_galactic_morphology_precedes_activity(
    test_db,
    object_id,
    classification_ids,
    support
):

    support("Galaxy")
    support("Spiral galaxy")
    support("Active galaxy")

    result = get_selection(test_db, object_id)

    assert result["classification_id"] == (
        classification_ids["Spiral galaxy"]
    )

    assert result["selection_method"] == "automatic"

    assert result["selection_required"] is False

    assert get_assignments(test_db, object_id) == {
        "Galaxy": False,
        "Spiral galaxy": True,
        "Active galaxy": False
    }

    assert get_object_type(
        test_db,
        object_id
    ) == "Spiral galaxy"

    with pytest.raises(ValueError):

        select_explicitly(
            test_db,
            object_id,
            classification_ids["Active galaxy"]
        )
