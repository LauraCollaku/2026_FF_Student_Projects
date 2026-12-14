
import pytest

from src.cosmic_discovery.database import (
    initialize_database,
    add_object,
    get_object,
    get_objects_by_type,
    get_all_objects,
   add_classification,
   assign_classification,
   get_object_classifications,
   set_primary_classification,
   add_identifier,
   get_object_identifiers,
   get_object_by_identifier,
   add_catalogue,
   add_catalogue_alias,
get_catalogue_aliases,
)

from src.cosmic_discovery.schema import apply_migrations


@pytest.fixture
def test_db(tmp_path):
    """Create an isolated, fully migrated database for each test."""

    database_path = tmp_path / "test_cosmic_discovery.db"

    initialize_database(database_path)
    apply_migrations(database_path)

    return database_path


# --------------------------------------------------
# ASTRONOMICAL OBJECT TESTS
# --------------------------------------------------



@pytest.fixture
def legacy_test_db(tmp_path):
    """Create a database before scientific assessment was introduced."""

    database_path = tmp_path / "legacy_cosmic_discovery.db"

    initialize_database(database_path)

    apply_migrations(
        database_path,
        target_version="012"
    )

    return database_path


def test_database_initialization(test_db):
    objects = get_all_objects(test_db)

    assert objects == []


def test_add_object(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        10.6847,
        41.2687,
        database_path=test_db
    )

    assert object_id == 1


def test_get_object(test_db):
    add_object(
        "Andromeda Galaxy",
        "Galaxy",
        10.6847,
        41.2687,
        database_path=test_db
    )

    result = get_object("Andromeda Galaxy", test_db)

    assert result["canonical_name"] == "Andromeda Galaxy"
    assert result["object_type"] == "Galaxy"


def test_get_objects_by_type(test_db):
    add_object("Andromeda Galaxy", "Galaxy", database_path=test_db)
    add_object("Milky Way", "Galaxy", database_path=test_db)
    add_object("Sun", "Star", database_path=test_db)

    galaxies = get_objects_by_type("Galaxy", test_db)

    assert len(galaxies) == 2


def test_get_all_objects(test_db):
    add_object("Andromeda Galaxy", "Galaxy", database_path=test_db)
    add_object("Sun", "Star", database_path=test_db)

    objects = get_all_objects(test_db)

    assert len(objects) == 2


def test_duplicate_object_is_rejected(test_db):
    add_object("Andromeda Galaxy", "Galaxy", database_path=test_db)

    with pytest.raises(ValueError, match="already exists"):
        add_object("Andromeda Galaxy", "Galaxy", database_path=test_db)


def test_invalid_right_ascension_is_rejected(test_db):
    with pytest.raises(ValueError):
        add_object(
            "Invalid Galaxy",
            "Galaxy",
            400,
            41,
            database_path=test_db
        )


def test_invalid_declination_is_rejected(test_db):
    with pytest.raises(ValueError):
        add_object(
            "Invalid Galaxy",
            "Galaxy",
            10,
            100,
            database_path=test_db
        )


def test_unknown_object_type_returns_empty_list(test_db):
    objects = get_objects_by_type("Unknown Type", test_db)

    assert objects == []


# --------------------------------------------------
# SCIENTIFIC CLASSIFICATION TESTS
# --------------------------------------------------

def test_add_classification(test_db):
    classification_id = add_classification(
        "Galaxy",
        "Galactic objects",
        "A large system of stars, gas, dust and dark matter.",
        database_path=test_db
    )

    assert classification_id == 1


def test_add_classification_rejects_empty_name(test_db):
    with pytest.raises(ValueError, match="non-empty string"):
        add_classification(
            "",
            "Galactic objects",
            database_path=test_db
        )


def test_duplicate_classification_is_rejected(test_db):
    add_classification(
        "Galaxy",
        "Galactic objects",
        database_path=test_db
    )

    with pytest.raises(ValueError, match="already exists"):
        add_classification(
            "Galaxy",
            "Galactic objects",
            database_path=test_db
        )


# --------------------------------------------------
# CLASSIFICATION ASSIGNMENT TESTS
# --------------------------------------------------

def test_first_classification_is_automatically_primary(legacy_test_db):
    object_id = add_object(
        "Crab Nebula",
        "Nebula",
        database_path=legacy_test_db
    )

    classification_id = add_classification(
        "Supernova remnant",
        "Stellar remnants",
        database_path=legacy_test_db
    )

    assign_classification(
        object_id,
        classification_id,
        database_path=legacy_test_db
    )

    from src.cosmic_discovery.database import get_connection

    with get_connection(legacy_test_db) as connection:
        result = connection.execute(
            """
            SELECT is_primary
            FROM object_classifications
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

    assert result["is_primary"] == 1


def test_object_can_have_multiple_classifications(legacy_test_db):
    object_id = add_object(
        "Crab Nebula",
        "Nebula",
        database_path=legacy_test_db
    )

    primary_id = add_classification(
        "Supernova remnant",
        "Stellar remnants",
        database_path=legacy_test_db
    )

    secondary_id = add_classification(
        "Nebula",
        "Interstellar objects",
        database_path=legacy_test_db
    )

    assign_classification(
        object_id,
        primary_id,
        database_path=legacy_test_db
    )

    assign_classification(
        object_id,
        secondary_id,
        database_path=legacy_test_db
    )

    from src.cosmic_discovery.database import get_connection

    with get_connection(legacy_test_db) as connection:
        results = connection.execute(
            """
            SELECT classification_id, is_primary
            FROM object_classifications
            WHERE object_id = ?
            ORDER BY classification_id
            """,
            (object_id,)
        ).fetchall()

    assert len(results) == 2
    assert results[0]["is_primary"] == 1
    assert results[1]["is_primary"] == 0


def test_new_primary_classification_replaces_old_primary(legacy_test_db):
    object_id = add_object(
        "Crab Nebula",
        "Nebula",
        database_path=legacy_test_db
    )

    first_id = add_classification(
        "Supernova remnant",
        "Stellar remnants",
        database_path=legacy_test_db
    )

    second_id = add_classification(
        "Nebula",
        "Interstellar objects",
        database_path=legacy_test_db
    )

    assign_classification(
        object_id,
        first_id,
        database_path=legacy_test_db
    )

    assign_classification(
        object_id,
        second_id,
        is_primary=True,
        database_path=legacy_test_db
    )

    from src.cosmic_discovery.database import get_connection

    with get_connection(legacy_test_db) as connection:
        results = connection.execute(
            """
            SELECT classification_id, is_primary
            FROM object_classifications
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchall()

    primary_classifications = [
        row["classification_id"]
        for row in results
        if row["is_primary"] == 1
    ]

    assert primary_classifications == [second_id]


def test_duplicate_classification_assignment_is_rejected(legacy_test_db):
    object_id = add_object(
        "Crab Nebula",
        "Nebula",
        database_path=legacy_test_db
    )

    classification_id = add_classification(
        "Supernova remnant",
        "Stellar remnants",
        database_path=legacy_test_db
    )

    assign_classification(
        object_id,
        classification_id,
        database_path=legacy_test_db
    )

    with pytest.raises(ValueError, match="already assigned"):
        assign_classification(
            object_id,
            classification_id,
            database_path=legacy_test_db
        )


def test_invalid_object_id_is_rejected(legacy_test_db):
    classification_id = add_classification(
        "Galaxy",
        "Galactic objects",
        database_path=legacy_test_db
    )

    with pytest.raises(ValueError, match="Object ID"):
        assign_classification(
            0,
            classification_id,
            database_path=legacy_test_db
        )

# --------------------------------------------------
# OBJECT CLASSIFICATION RETRIEVAL TESTS
# --------------------------------------------------

def test_get_object_classifications(legacy_test_db):
    object_id = add_object(
        "Crab Nebula",
        "Nebula",
        database_path=legacy_test_db
    )

    primary_id = add_classification(
        "Supernova remnant",
        "Stellar remnants",
        "The expanding remains of an exploded star.",
        database_path=legacy_test_db
    )

    secondary_id = add_classification(
        "Nebula",
        "Interstellar objects",
        "A cloud of gas and dust in space.",
        database_path=legacy_test_db
    )

    assign_classification(
        object_id,
        primary_id,
        database_path=legacy_test_db
    )

    assign_classification(
        object_id,
        secondary_id,
        database_path=legacy_test_db
    )

    results = get_object_classifications(object_id, legacy_test_db)

    assert len(results) == 2
    assert results[0]["classification_name"] == "Supernova remnant"
    assert results[0]["is_primary"] == 1
    assert results[1]["classification_name"] == "Nebula"
    assert results[1]["is_primary"] == 0


def test_get_object_classifications_returns_empty_list(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    results = get_object_classifications(object_id, test_db)

    assert results == []


def test_get_object_classifications_rejects_invalid_id(test_db):
    with pytest.raises(ValueError, match="Object ID"):
        get_object_classifications(0, test_db)

# --------------------------------------------------
# PRIMARY CLASSIFICATION UPDATE TESTS
# --------------------------------------------------

def test_set_primary_classification(legacy_test_db):
    object_id = add_object(
        "Crab Nebula",
        "Nebula",
        database_path=legacy_test_db
    )

    first_id = add_classification(
        "Supernova remnant",
        "Stellar remnants",
        database_path=legacy_test_db
    )

    second_id = add_classification(
        "Nebula",
        "Interstellar objects",
        database_path=legacy_test_db
    )

    assign_classification(
        object_id,
        first_id,
        database_path=legacy_test_db
    )

    assign_classification(
        object_id,
        second_id,
        database_path=legacy_test_db
    )

    set_primary_classification(
        object_id,
        second_id,
        database_path=legacy_test_db
    )

    results = get_object_classifications(object_id, legacy_test_db)

    assert results[0]["classification_name"] == "Nebula"
    assert results[0]["is_primary"] == 1
    assert results[1]["classification_name"] == "Supernova remnant"
    assert results[1]["is_primary"] == 0


def test_set_primary_classification_rejects_unassigned_classification(legacy_test_db):
    object_id = add_object(
        "Crab Nebula",
        "Nebula",
        database_path=legacy_test_db
    )

    first_id = add_classification(
        "Supernova remnant",
        "Stellar remnants",
        database_path=legacy_test_db
    )

    second_id = add_classification(
        "Nebula",
        "Interstellar objects",
        database_path=legacy_test_db
    )

    assign_classification(
        object_id,
        first_id,
        database_path=legacy_test_db
    )

    with pytest.raises(ValueError, match="not assigned"):
        set_primary_classification(
            object_id,
            second_id,
            database_path=legacy_test_db
        )


def test_set_primary_classification_rejects_invalid_object_id(legacy_test_db):
    with pytest.raises(ValueError, match="Object ID"):
        set_primary_classification(
            0,
            1,
            database_path=legacy_test_db
        )


def test_set_primary_classification_rejects_invalid_classification_id(legacy_test_db):
    with pytest.raises(ValueError, match="Classification ID"):
        set_primary_classification(
            1,
            0,
            database_path=legacy_test_db
        )

# --------------------------------------------------
# ASTRONOMICAL IDENTIFIER TESTS
# --------------------------------------------------

def test_add_alias(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    identifier_id = add_identifier(
        object_id,
        "M31",
        "alias",
        database_path=test_db
    )

    assert identifier_id == 1


def test_add_catalogue_identifier(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    identifier_id = add_identifier(
        object_id,
        "NGC 224",
        "catalogue_id",
        catalogue_name="NGC",
        database_path=test_db
    )

    assert identifier_id == 1


def test_duplicate_alias_is_rejected(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    add_identifier(
        object_id,
        "M31",
        "alias",
        database_path=test_db
    )

    with pytest.raises(ValueError, match="Could not add identifier"):
        add_identifier(
            object_id,
            "m31",
            "alias",
            database_path=test_db
        )


def test_duplicate_catalogue_identifier_is_rejected(test_db):
    first_object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    second_object_id = add_object(
        "Another Galaxy",
        "Galaxy",
        database_path=test_db
    )

    add_identifier(
        first_object_id,
        "224",
        "catalogue_id",
        catalogue_name="NGC",
        database_path=test_db
    )

    with pytest.raises(ValueError, match="Could not add identifier"):
        add_identifier(
            second_object_id,
            "224",
            "catalogue_id",
            catalogue_name="NGC",
            database_path=test_db
        )


def test_catalogue_identifier_requires_catalogue_name(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    with pytest.raises(ValueError, match="Catalogue name is required"):
        add_identifier(
            object_id,
            "NGC 224",
            "catalogue_id",
            database_path=test_db
        )


def test_identifier_rejects_invalid_object_id(test_db):
    with pytest.raises(ValueError, match="Could not add identifier"):
        add_identifier(
            999,
            "M31",
            "alias",
            database_path=test_db
        )

# --------------------------------------------------
# OBJECT IDENTIFIER RETRIEVAL TESTS
# --------------------------------------------------

def test_get_object_identifiers(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    add_identifier(
        object_id,
        "M31",
        "alias",
        database_path=test_db
    )

    add_identifier(
        object_id,
        "NGC 224",
        "catalogue_id",
        catalogue_name="NGC",
        database_path=test_db
    )

    results = get_object_identifiers(object_id, test_db)

    assert len(results) == 2

    identifiers = {
        result["identifier_value"]: result
        for result in results
    }

    assert identifiers["M31"]["identifier_type"] == "alias"
    assert identifiers["M31"]["catalogue_name"] is None

    assert identifiers["NGC 224"]["identifier_type"] == "catalogue_id"
    assert identifiers["NGC 224"]["catalogue_name"] == "NGC"


def test_get_object_identifiers_returns_empty_list(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    results = get_object_identifiers(object_id, test_db)

    assert results == []


def test_get_object_identifiers_rejects_invalid_id(test_db):
    with pytest.raises(ValueError, match="Object ID"):
        get_object_identifiers(0, test_db)


# --------------------------------------------------
# ASTRONOMICAL OBJECT IDENTIFIER SEARCH TESTS
# --------------------------------------------------

def test_get_object_by_canonical_name(test_db):
    add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    result = get_object_by_identifier(
        "Andromeda Galaxy",
        database_path=test_db
    )

    assert result is not None
    assert result["canonical_name"] == "Andromeda Galaxy"


def test_get_object_by_alias(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    add_identifier(
        object_id,
        "M31",
        "alias",
        database_path=test_db
    )

    result = get_object_by_identifier(
        "m31",
        database_path=test_db
    )

    assert result is not None
    assert result["canonical_name"] == "Andromeda Galaxy"


def test_get_object_by_catalogue_identifier(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    add_identifier(
        object_id,
        "NGC 224",
        "catalogue_id",
        catalogue_name="NGC",
        database_path=test_db
    )

    result = get_object_by_identifier(
        "NGC 224",
        catalogue_name="NGC",
        database_path=test_db
    )

    assert result is not None
    assert result["canonical_name"] == "Andromeda Galaxy"


def test_get_object_by_identifier_returns_none_when_not_found(test_db):
    result = get_object_by_identifier(
        "Unknown Object",
        database_path=test_db
    )

    assert result is None


def test_ambiguous_catalogue_identifier_requires_catalogue_name(test_db):
    first_id = add_object(
        "Galaxy Alpha",
        "Galaxy",
        database_path=test_db
    )

    second_id = add_object(
        "Galaxy Beta",
        "Galaxy",
        database_path=test_db
    )

    add_identifier(
        first_id,
        "12345",
        "catalogue_id",
        catalogue_name="Catalogue A",
        database_path=test_db
    )

    add_identifier(
        second_id,
        "12345",
        "catalogue_id",
        catalogue_name="Catalogue B",
        database_path=test_db
    )

    with pytest.raises(ValueError, match="ambiguous"):
        get_object_by_identifier(
            "12345",
            database_path=test_db
        )

    result = get_object_by_identifier(
        "12345",
        catalogue_name="Catalogue A",
        database_path=test_db
    )

    assert result["canonical_name"] == "Galaxy Alpha"



# --------------------------------------------------
# ASTRONOMICAL CATALOGUE REGISTRY TESTS
# --------------------------------------------------

def test_add_catalogue(test_db):
    catalogue_id = add_catalogue(
        canonical_name="NGC",
        full_name="New General Catalogue",
        official_url="https://example.org/ngc",
        description="A catalogue of nebulae and star clusters.",
        database_path=test_db
    )

    assert catalogue_id == 1


def test_add_catalogue_without_optional_fields(test_db):
    catalogue_id = add_catalogue(
        canonical_name="PGC",
        database_path=test_db
    )

    assert catalogue_id == 1


def test_duplicate_catalogue_is_rejected(test_db):
    add_catalogue(
        canonical_name="NGC",
        database_path=test_db
    )

    with pytest.raises(ValueError, match="already exists"):
        add_catalogue(
            canonical_name="NGC",
            database_path=test_db
        )


def test_catalogue_name_is_required(test_db):
    with pytest.raises(ValueError, match="non-empty string"):
        add_catalogue(
            canonical_name="",
            database_path=test_db
        )

def test_add_catalogue_alias(test_db):
    catalogue_id = add_catalogue(
        canonical_name="SIMBAD",
        database_path=test_db
    )

    alias_id = add_catalogue_alias(
        catalogue_id=catalogue_id,
        alias="Set of Identifications, Measurements and Bibliography",
        database_path=test_db
    )

    assert isinstance(alias_id, int)
    assert alias_id > 0


def test_add_multiple_aliases_to_same_catalogue(test_db):
    catalogue_id = add_catalogue(
        canonical_name="SIMBAD",
        database_path=test_db
    )

    first_alias = add_catalogue_alias(
        catalogue_id,
        "SIMBAD Database",
        test_db
    )

    second_alias = add_catalogue_alias(
        catalogue_id,
        "Set of Identifications",
        test_db
    )

    assert first_alias != second_alias


def test_same_alias_can_belong_to_different_catalogues(test_db):
    first_catalogue = add_catalogue(
        canonical_name="SIMBAD",
        database_path=test_db
    )

    second_catalogue = add_catalogue(
        canonical_name="VizieR",
        database_path=test_db
    )

    add_catalogue_alias(first_catalogue, "Astronomy Archive", test_db)
    add_catalogue_alias(second_catalogue, "Astronomy Archive", test_db)


def test_duplicate_alias_in_same_catalogue_is_rejected(test_db):
    catalogue_id = add_catalogue(
        canonical_name="SIMBAD",
        database_path=test_db
    )

    add_catalogue_alias(catalogue_id, "SIMBAD Database", test_db)

    with pytest.raises(ValueError):
        add_catalogue_alias(
            catalogue_id,
            "  simbad database  ",
            test_db
        )


def test_alias_for_nonexistent_catalogue_is_rejected(test_db):
    with pytest.raises(ValueError):
        add_catalogue_alias(
            9999,
            "Unknown Catalogue",
            test_db
        )


def test_empty_catalogue_alias_is_rejected(test_db):
    catalogue_id = add_catalogue(
        canonical_name="SIMBAD",
        database_path=test_db
    )

    with pytest.raises(ValueError):
        add_catalogue_alias(
            catalogue_id,
            "   ",
            test_db
        )

def test_get_catalogue_aliases(test_db):
    catalogue_id = add_catalogue(
        canonical_name="SIMBAD",
        database_path=test_db
    )

    add_catalogue_alias(
        catalogue_id,
        "SIMBAD Database",
        test_db
    )

    add_catalogue_alias(
        catalogue_id,
        "Astronomical Database",
        test_db
    )

    aliases = get_catalogue_aliases(catalogue_id, test_db)

    assert len(aliases) == 2
    assert aliases[0]["alias"] == "SIMBAD Database"
    assert aliases[1]["alias"] == "Astronomical Database"


def test_get_catalogue_aliases_returns_complete_records(test_db):
    catalogue_id = add_catalogue(
        canonical_name="VizieR",
        database_path=test_db
    )

    add_catalogue_alias(
        catalogue_id,
        "VizieR Archive",
        test_db
    )

    aliases = get_catalogue_aliases(catalogue_id, test_db)

    assert len(aliases) == 1
    assert aliases[0]["catalogue_id"] == catalogue_id
    assert aliases[0]["alias_id"] > 0
    assert aliases[0]["alias"] == "VizieR Archive"
    assert aliases[0]["added_at"] is not None


def test_get_catalogue_aliases_returns_empty_list(test_db):
    catalogue_id = add_catalogue(
        canonical_name="SIMBAD",
        database_path=test_db
    )

    aliases = get_catalogue_aliases(catalogue_id, test_db)

    assert aliases == []


def test_get_catalogue_aliases_rejects_invalid_id(test_db):
    with pytest.raises(ValueError):
        get_catalogue_aliases(0, test_db)

def test_add_identifier_using_catalogue_id(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    catalogue_id = add_catalogue(
        canonical_name="Messier",
        database_path=test_db
    )

    identifier_id = add_identifier(
        object_id=object_id,
        identifier_value="M31",
        identifier_type="catalogue_id",
        catalogue_id=catalogue_id,
        database_path=test_db
    )

    assert isinstance(identifier_id, int)
    assert identifier_id > 0


def test_catalogue_identifier_stores_catalogue_id(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    catalogue_id = add_catalogue(
        canonical_name="Messier",
        database_path=test_db
    )

    add_identifier(
        object_id=object_id,
        identifier_value="M31",
        identifier_type="catalogue_id",
        catalogue_id=catalogue_id,
        database_path=test_db
    )

    identifiers = get_object_identifiers(
        object_id,
        test_db
    )

    assert len(identifiers) == 1
    assert identifiers[0]["catalogue_id"] == catalogue_id
    assert identifiers[0]["catalogue_name"] == "Messier"


def test_nonexistent_catalogue_id_is_rejected(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    with pytest.raises(ValueError, match="catalogue does not exist"):
        add_identifier(
            object_id=object_id,
            identifier_value="M31",
            identifier_type="catalogue_id",
            catalogue_id=9999,
            database_path=test_db
        )


def test_mismatched_catalogue_name_and_id_are_rejected(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    catalogue_id = add_catalogue(
        canonical_name="Messier",
        database_path=test_db
    )

    with pytest.raises(ValueError, match="does not match"):
        add_identifier(
            object_id=object_id,
            identifier_value="M31",
            identifier_type="catalogue_id",
            catalogue_id=catalogue_id,
            catalogue_name="NGC",
            database_path=test_db
        )

def test_search_identifier_by_catalogue_id(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    catalogue_id = add_catalogue(
        canonical_name="Messier",
        database_path=test_db
    )

    add_identifier(
        object_id=object_id,
        identifier_value="M31",
        identifier_type="catalogue_id",
        catalogue_id=catalogue_id,
        database_path=test_db
    )

    result = get_object_by_identifier(
        "M31",
        catalogue_id=catalogue_id,
        database_path=test_db
    )

    assert result["object_id"] == object_id


def test_search_identifier_by_catalogue_name(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    catalogue_id = add_catalogue(
        canonical_name="Messier",
        database_path=test_db
    )

    add_identifier(
        object_id=object_id,
        identifier_value="M31",
        identifier_type="catalogue_id",
        catalogue_id=catalogue_id,
        database_path=test_db
    )

    result = get_object_by_identifier(
        "M31",
        catalogue_name="Messier",
        database_path=test_db
    )

    assert result["object_id"] == object_id


def test_search_identifier_by_catalogue_alias(test_db):
    object_id = add_object(
        "Andromeda Galaxy",
        "Galaxy",
        database_path=test_db
    )

    catalogue_id = add_catalogue(
        canonical_name="Messier",
        database_path=test_db
    )

    add_catalogue_alias(
        catalogue_id,
        "Messier Catalogue",
        test_db
    )

    add_identifier(
        object_id=object_id,
        identifier_value="M31",
        identifier_type="catalogue_id",
        catalogue_id=catalogue_id,
        database_path=test_db
    )

    result = get_object_by_identifier(
        "M31",
        catalogue_name="Messier Catalogue",
        database_path=test_db
    )

    assert result["object_id"] == object_id


def test_catalogue_identifier_search_detects_ambiguity(test_db):
    first_object_id = add_object(
        "First Galaxy",
        "Galaxy",
        database_path=test_db
    )

    second_object_id = add_object(
        "Second Galaxy",
        "Galaxy",
        database_path=test_db
    )

    first_catalogue_id = add_catalogue(
        canonical_name="Catalogue A",
        database_path=test_db
    )

    second_catalogue_id = add_catalogue(
        canonical_name="Catalogue B",
        database_path=test_db
    )

    add_identifier(
        first_object_id,
        "X123",
        "catalogue_id",
        database_path=test_db,
        catalogue_id=first_catalogue_id
    )

    add_identifier(
        second_object_id,
        "X123",
        "catalogue_id",
        database_path=test_db,
        catalogue_id=second_catalogue_id
    )

    with pytest.raises(ValueError, match="ambiguous"):
        get_object_by_identifier(
            "X123",
            database_path=test_db
        )
