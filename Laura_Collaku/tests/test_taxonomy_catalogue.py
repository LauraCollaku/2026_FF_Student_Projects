"""Tests for scientific taxonomy catalogue validation and installation."""

from copy import deepcopy

import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    get_connection
)

from src.cosmic_discovery.schema import (
    apply_migrations
)

from src.cosmic_discovery.taxonomy_catalogue import (
    TAXONOMY_VERSION,
    CLASSIFICATION_DEFINITIONS,
    CLASSIFICATION_HIERARCHY
)

from src.cosmic_discovery.taxonomy_validator import (
    validate_taxonomy_catalogue
)

from src.cosmic_discovery.taxonomy_initializer import (
    initialize_scientific_taxonomy
)

from src.cosmic_discovery.taxonomy import (
    add_taxonomy_classification,
    get_taxonomy_classifications,
    get_classification_paths,
    is_classification_descendant
)


@pytest.fixture
def test_db(tmp_path):

    database_path = tmp_path / "taxonomy.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    return database_path


@pytest.fixture
def catalogue():

    return (
        deepcopy(CLASSIFICATION_DEFINITIONS),
        deepcopy(CLASSIFICATION_HIERARCHY)
    )


def database_snapshot(database_path):

    with get_connection(database_path) as connection:

        classifications = connection.execute(
            """
            SELECT *
            FROM classifications
            ORDER BY classification_id
            """
        ).fetchall()

        hierarchy = connection.execute(
            """
            SELECT *
            FROM classification_hierarchy
            ORDER BY parent_classification_id,
                     child_classification_id
            """
        ).fetchall()

        return {
            "classifications": [
                tuple(row) for row in classifications
            ],
            "hierarchy": [
                tuple(row) for row in hierarchy
            ]
        }


# ============================================================
# CATALOGUE VALIDATION
# ============================================================


def test_catalogue_is_valid():

    result = validate_taxonomy_catalogue()

    assert result["valid"] is True

    assert result["classification_count"] == len(
        CLASSIFICATION_DEFINITIONS
    )

    assert result["hierarchy_count"] == len(
        CLASSIFICATION_HIERARCHY
    )


def test_catalogue_contains_fundamental_root():

    result = validate_taxonomy_catalogue()

    assert "Astronomical entity" in result["roots"]


def test_catalogue_has_roots():

    result = validate_taxonomy_catalogue()

    assert result["root_count"] > 0

    assert result["root_count"] == len(
        result["roots"]
    )


def test_empty_catalogue_rejected():

    with pytest.raises(ValueError):

        validate_taxonomy_catalogue([], [])


@pytest.mark.parametrize(
    "definitions",
    [1, True, "invalid", {}]
)
def test_invalid_definitions_container(definitions):

    with pytest.raises(ValueError):

        validate_taxonomy_catalogue(
            definitions,
            []
        )


@pytest.mark.parametrize(
    "hierarchy",
    [1, True, "invalid", {}]
)
def test_invalid_hierarchy_container(hierarchy):

    with pytest.raises(ValueError):

        validate_taxonomy_catalogue(
            CLASSIFICATION_DEFINITIONS,
            hierarchy
        )


def test_invalid_definition(catalogue):

    definitions, hierarchy = catalogue

    definitions.append("invalid")

    with pytest.raises(ValueError):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


@pytest.mark.parametrize(
    "field",
    [
        "classification_name",
        "classification_group",
        "classification_dimension",
        "description"
    ]
)
def test_missing_required_field(catalogue, field):

    definitions, hierarchy = catalogue

    del definitions[0][field]

    with pytest.raises(ValueError):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


@pytest.mark.parametrize(
    "value",
    [None, "", "   ", 1, True, [], {}]
)
def test_invalid_classification_name(catalogue, value):

    definitions, hierarchy = catalogue

    definitions[0]["classification_name"] = value

    with pytest.raises(ValueError):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


def test_invalid_dimension(catalogue):

    definitions, hierarchy = catalogue

    definitions[0]["classification_dimension"] = (
        "invalid_dimension"
    )

    with pytest.raises(ValueError):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


def test_unexpected_whitespace(catalogue):

    definitions, hierarchy = catalogue

    definitions[0]["description"] += " "

    with pytest.raises(ValueError):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


def test_duplicate_classification(catalogue):

    definitions, hierarchy = catalogue

    definitions.append(
        deepcopy(definitions[0])
    )

    with pytest.raises(ValueError, match="Duplicate"):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


def test_case_insensitive_duplicate(catalogue):

    definitions, hierarchy = catalogue

    duplicate = deepcopy(definitions[0])

    duplicate["classification_name"] = (
        duplicate["classification_name"].upper()
    )

    definitions.append(duplicate)

    with pytest.raises(ValueError, match="Duplicate"):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


def test_unknown_parent(catalogue):

    definitions, hierarchy = catalogue

    hierarchy.append({
        "child": "Galaxy",
        "parent": "Unknown classification"
    })

    with pytest.raises(ValueError, match="Unknown parent"):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


def test_unknown_child(catalogue):

    definitions, hierarchy = catalogue

    hierarchy.append({
        "child": "Unknown classification",
        "parent": "Galaxy"
    })

    with pytest.raises(ValueError, match="Unknown child"):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


def test_duplicate_hierarchy_link(catalogue):

    definitions, hierarchy = catalogue

    hierarchy.append(
        deepcopy(hierarchy[0])
    )

    with pytest.raises(
        ValueError,
        match="Duplicate hierarchy"
    ):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


def test_self_referencing_classification(catalogue):

    definitions, hierarchy = catalogue

    hierarchy.append({
        "child": "Galaxy",
        "parent": "Galaxy"
    })

    with pytest.raises(ValueError, match="Self-referencing"):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


def test_direct_cycle(catalogue):

    definitions, hierarchy = catalogue

    hierarchy.append({
        "child": "Galaxy",
        "parent": "Spiral galaxy"
    })

    with pytest.raises(ValueError, match="Circular"):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


def test_indirect_cycle(catalogue):

    definitions, hierarchy = catalogue

    hierarchy.append({
        "child": "Galaxy",
        "parent": "Barred spiral galaxy"
    })

    with pytest.raises(ValueError, match="Circular"):

        validate_taxonomy_catalogue(
            definitions,
            hierarchy
        )


def test_validation_does_not_modify_catalogue(catalogue):

    definitions, hierarchy = catalogue

    original_definitions = deepcopy(definitions)
    original_hierarchy = deepcopy(hierarchy)

    validate_taxonomy_catalogue(
        definitions,
        hierarchy
    )

    assert definitions == original_definitions
    assert hierarchy == original_hierarchy


# ============================================================
# CATALOGUE INSTALLATION
# ============================================================


def test_first_installation(test_db):

    result = initialize_scientific_taxonomy(test_db)

    assert result["taxonomy_version"] == TAXONOMY_VERSION

    assert result["inserted_classifications"] == len(
        CLASSIFICATION_DEFINITIONS
    )

    assert result["inserted_links"] == len(
        CLASSIFICATION_HIERARCHY
    )

    assert result["existing_classifications"] == 0
    assert result["existing_links"] == 0


def test_repeated_installation(test_db):

    initialize_scientific_taxonomy(test_db)

    before = database_snapshot(test_db)

    result = initialize_scientific_taxonomy(test_db)

    after = database_snapshot(test_db)

    assert result["inserted_classifications"] == 0
    assert result["inserted_links"] == 0

    assert result["existing_classifications"] == len(
        CLASSIFICATION_DEFINITIONS
    )

    assert result["existing_links"] == len(
        CLASSIFICATION_HIERARCHY
    )

    assert before == after


def test_all_definitions_preserved(test_db):

    initialize_scientific_taxonomy(test_db)

    rows = get_taxonomy_classifications(
        database_path=test_db
    )

    actual = {
        row["classification_name"]: row
        for row in rows
    }

    for definition in CLASSIFICATION_DEFINITIONS:

        name = definition["classification_name"]

        for field, value in definition.items():

            assert actual[name][field] == value


def test_all_hierarchy_links_preserved(test_db):

    initialize_scientific_taxonomy(test_db)

    with get_connection(test_db) as connection:

        rows = connection.execute(
            """
            SELECT
                parent.classification_name AS parent,
                child.classification_name AS child

            FROM classification_hierarchy AS h

            JOIN classifications AS parent
                ON parent.classification_id
                = h.parent_classification_id

            JOIN classifications AS child
                ON child.classification_id
                = h.child_classification_id
            """
        ).fetchall()

    actual = {
        (row["parent"], row["child"])
        for row in rows
    }

    expected = {
        (link["parent"], link["child"])
        for link in CLASSIFICATION_HIERARCHY
    }

    assert actual == expected


def test_existing_matching_definition(test_db):

    definition = CLASSIFICATION_DEFINITIONS[0]

    add_taxonomy_classification(
        **definition,
        database_path=test_db
    )

    result = initialize_scientific_taxonomy(test_db)

    assert result["existing_classifications"] == 1

    assert result["inserted_classifications"] == (
        len(CLASSIFICATION_DEFINITIONS) - 1
    )


def test_unrelated_classification_preserved(test_db):

    custom_id = add_taxonomy_classification(
        "Custom scientific concept",
        "Experimental astronomy",
        "physical_nature",
        description="A custom classification.",
        database_path=test_db
    )

    initialize_scientific_taxonomy(test_db)

    rows = get_taxonomy_classifications(
        database_path=test_db
    )

    assert any(
        row["classification_id"] == custom_id
        for row in rows
    )


def test_conflicting_definition_rolls_back(test_db):

    definition = CLASSIFICATION_DEFINITIONS[-1]

    add_taxonomy_classification(
        definition["classification_name"],
        definition["classification_group"],
        definition["classification_dimension"],
        description="Conflicting scientific definition.",
        database_path=test_db
    )

    before = database_snapshot(test_db)

    with pytest.raises(ValueError, match="Conflicting"):

        initialize_scientific_taxonomy(test_db)

    after = database_snapshot(test_db)

    assert before == after


def test_case_conflict_rolls_back(test_db):

    definition = CLASSIFICATION_DEFINITIONS[-1]

    add_taxonomy_classification(
        definition["classification_name"].upper(),
        definition["classification_group"],
        definition["classification_dimension"],
        description=definition["description"],
        database_path=test_db
    )

    before = database_snapshot(test_db)

    with pytest.raises(ValueError, match="Conflicting"):

        initialize_scientific_taxonomy(test_db)

    assert database_snapshot(test_db) == before


def test_ambiguous_existing_classifications(test_db):

    definition = CLASSIFICATION_DEFINITIONS[0]

    with get_connection(test_db) as connection:

        for name in (
            definition["classification_name"],
            definition["classification_name"].upper()
        ):

            connection.execute(
                """
                INSERT INTO classifications (
                    classification_name,
                    classification_group,
                    classification_dimension,
                    description
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    name,
                    definition["classification_group"],
                    definition["classification_dimension"],
                    definition["description"]
                )
            )

    before = database_snapshot(test_db)

    with pytest.raises(ValueError, match="Ambiguous"):

        initialize_scientific_taxonomy(test_db)

    assert database_snapshot(test_db) == before


def test_hierarchy_failure_rolls_back(test_db):

    import sqlite3

    with get_connection(test_db) as connection:

        connection.execute(
            """
            CREATE TRIGGER reject_test_hierarchy

            BEFORE INSERT ON classification_hierarchy

            BEGIN

                SELECT RAISE(
                    ABORT,
                    'Simulated hierarchy installation failure'
                );

            END
            """
        )

    before = database_snapshot(test_db)

    with pytest.raises(sqlite3.IntegrityError):

        initialize_scientific_taxonomy(test_db)

    assert database_snapshot(test_db) == before


def test_database_integrity(test_db):

    initialize_scientific_taxonomy(test_db)

    with get_connection(test_db) as connection:

        integrity = connection.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        violations = connection.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

    assert integrity == "ok"
    assert not violations


# ============================================================
# SCIENTIFIC HIERARCHY INTEGRATION
# ============================================================


@pytest.fixture
def installed_taxonomy(test_db):

    initialize_scientific_taxonomy(test_db)

    rows = get_taxonomy_classifications(
        database_path=test_db
    )

    ids = {
        row["classification_name"]:
        row["classification_id"]
        for row in rows
    }

    return test_db, ids


@pytest.mark.parametrize(
    "child,parent",
    [
        ("Neutron star", "Compact object"),
        ("Neutron star", "Stellar remnant"),
        ("Magnetar", "Neutron star"),
        ("Barred spiral galaxy", "Galaxy"),
        ("Hot Jupiter", "Exoplanet"),
        ("Hot Jupiter", "Gas giant"),
        ("Galaxy group", "Astronomical structure"),
        ("High-mass X-ray binary", "Binary stellar system"),
        ("Binary neutron star merger", "Astronomical event"),
        ("Quasar", "Active galactic nucleus")
    ]
)
def test_scientific_hierarchy(
    installed_taxonomy,
    child,
    parent
):

    db, ids = installed_taxonomy

    assert is_classification_descendant(
        ids[child],
        ids[parent],
        database_path=db
    ) is True


@pytest.mark.parametrize(
    "child,parent",
    [
        ("Galaxy", "Active galactic nucleus"),
        ("Active galactic nucleus", "Galaxy"),
        ("Black hole", "Galaxy"),
        ("High-mass X-ray binary", "Black hole"),
        ("Supernova remnant", "Supernova"),
        ("Planetary nebula", "Planet")
    ]
)
def test_distinct_scientific_concepts(
    installed_taxonomy,
    child,
    parent
):

    db, ids = installed_taxonomy

    assert is_classification_descendant(
        ids[child],
        ids[parent],
        database_path=db
    ) is False


def test_neutron_star_multiple_paths(installed_taxonomy):

    db, ids = installed_taxonomy

    paths = get_classification_paths(
        ids["Neutron star"],
        database_path=db
    )

    names = [
        [
            row["classification_name"]
            for row in path
        ]
        for path in paths
    ]

    assert len(names) >= 2

    assert any(
        "Compact object" in path
        for path in names
    )

    assert any(
        "Stellar remnant" in path
        for path in names
    )

    assert all(
        path[-1] == "Neutron star"
        for path in names
    )

