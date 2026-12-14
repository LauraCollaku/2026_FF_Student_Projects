"""Regression tests for database-connected scientific research resolution."""

import sqlite3

from pathlib import Path

import pytest

from src.cosmic_discovery.database import get_connection

from src.cosmic_discovery.taxonomy_catalogue import (
    CLASSIFICATION_DEFINITIONS,
    CLASSIFICATION_HIERARCHY,
)

from src.cosmic_discovery.research_mappings import (
    VALID_CLASSIFICATIONS,
)

from src.cosmic_discovery.research_initializer import (
    initialize_research_registry,
)

from src.cosmic_discovery.research_mapping_initializer import (
    ResearchMappingRegistryError,
    initialize_research_mappings,
)

from src.cosmic_discovery.research_inheritance import (
    resolve_classification_research_topics,
)

from src.cosmic_discovery.research_resolution import (
    ResearchResolutionError,
    research_read_connection,
    resolve_database_research_topics,
    resolve_entity_research_topics,
)


MIGRATIONS = (
    Path(__file__).resolve().parents[1]
    / "src"
    / "cosmic_discovery"
    / "migrations"
)


# ============================================================
# ISOLATED SCIENTIFIC DATABASE
# ============================================================


@pytest.fixture
def resolution_database(tmp_path):

    database = tmp_path / "resolution_test.db"

    with get_connection(database) as connection:

        connection.executescript(
            """
            CREATE TABLE schema_migrations (
                version TEXT PRIMARY KEY,
                description TEXT NOT NULL,
                applied_at TEXT NOT NULL
                    DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE classifications (
                classification_id INTEGER PRIMARY KEY,
                classification_name TEXT NOT NULL UNIQUE,
                classification_group TEXT NOT NULL,
                classification_dimension TEXT,
                description TEXT
            );

            CREATE TABLE classification_hierarchy (
                child_classification_id INTEGER NOT NULL,
                parent_classification_id INTEGER NOT NULL,

                PRIMARY KEY (
                    child_classification_id,
                    parent_classification_id
                ),

                FOREIGN KEY (child_classification_id)
                    REFERENCES classifications(classification_id),

                FOREIGN KEY (parent_classification_id)
                    REFERENCES classifications(classification_id)
            );

            CREATE TABLE astronomical_objects (
                object_id INTEGER PRIMARY KEY,
                canonical_name TEXT NOT NULL UNIQUE,
                object_type TEXT NOT NULL,
                entity_kind TEXT NOT NULL,
                entity_kind_status TEXT NOT NULL
            );

            CREATE TABLE classification_claims (
                claim_id INTEGER PRIMARY KEY,
                object_id INTEGER NOT NULL,
                classification_id INTEGER NOT NULL,
                scientific_status TEXT NOT NULL,
                review_required INTEGER NOT NULL DEFAULT 0,

                UNIQUE (object_id, classification_id),

                FOREIGN KEY (object_id)
                    REFERENCES astronomical_objects(object_id),

                FOREIGN KEY (classification_id)
                    REFERENCES classifications(classification_id)
            );
            """
        )

        connection.executemany(
            """
            INSERT INTO classifications (
                classification_name,
                classification_group,
                classification_dimension,
                description
            )
            VALUES (?, ?, ?, ?)
            """,
            [
                (
                    definition["classification_name"],
                    definition["classification_group"],
                    definition["classification_dimension"],
                    definition["description"],
                )
                for definition in CLASSIFICATION_DEFINITIONS
            ]
        )

        identifiers = {
            row["classification_name"]:
                row["classification_id"]
            for row in connection.execute(
                "SELECT * FROM classifications"
            )
        }

        connection.executemany(
            """
            INSERT INTO classification_hierarchy (
                child_classification_id,
                parent_classification_id
            )
            VALUES (?, ?)
            """,
            [
                (
                    identifiers[edge["child"]],
                    identifiers[edge["parent"]],
                )
                for edge in CLASSIFICATION_HIERARCHY
            ]
        )

        connection.executemany(
            """
            INSERT INTO astronomical_objects (
                object_id,
                canonical_name,
                object_type,
                entity_kind,
                entity_kind_status
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (
                    1,
                    "Synthetic black hole",
                    "Stellar-mass black hole",
                    "object",
                    "resolved",
                ),
                (
                    2,
                    "Synthetic neutron star",
                    "Neutron star",
                    "object",
                    "resolved",
                ),
                (
                    3,
                    "Synthetic unclassified entity",
                    "Unclassified",
                    "object",
                    "unresolved",
                ),
                (
                    4,
                    "Synthetic review entity",
                    "Spiral galaxy",
                    "system",
                    "resolved",
                ),
            ]
        )

        claims = [
            (1, "Stellar-mass black hole", "supported", 0),
            (2, "Neutron star", "supported", 0),
            (2, "X-ray source", "supported", 0),
            (2, "Gamma-ray source", "candidate", 0),
            (3, "Star", "candidate", 0),
            (4, "Spiral galaxy", "supported", 1),
        ]

        connection.executemany(
            """
            INSERT INTO classification_claims (
                object_id,
                classification_id,
                scientific_status,
                review_required
            )
            VALUES (?, ?, ?, ?)
            """,
            [
                (
                    object_id,
                    identifiers[classification],
                    status,
                    review,
                )
                for (
                    object_id,
                    classification,
                    status,
                    review
                ) in claims
            ]
        )

        for version in ("043", "044"):

            files = list(
                MIGRATIONS.glob(f"{version}_*.sql")
            )

            assert len(files) == 1

            connection.executescript(
                files[0].read_text(encoding="utf-8")
            )

    initialize_research_registry(database)

    initialize_research_mappings(database)

    return database


def topic_keys(plan, bucket="included_topics"):

    return {
        topic["topic_key"]
        for topic in plan[bucket]
    }


# ============================================================
# COMPLETE CATALOGUE AND DATABASE AGREEMENT
# ============================================================


def test_every_classification_matches_catalogue(
    resolution_database
):

    for classification in sorted(VALID_CLASSIFICATIONS):

        expected = resolve_classification_research_topics(
            classification
        )

        actual = resolve_database_research_topics(
            classification,
            resolution_database
        )

        for bucket in (
            "included_topics",
            "excluded_topics",
            "conflicting_topics",
        ):

            assert actual[bucket] == expected[bucket], (
                classification,
                bucket
            )

        assert actual["summary"] == expected["summary"]

        assert (
            actual["relevant_classifications"]
            == expected["relevant_classifications"]
        )


# ============================================================
# ENTITY RESEARCH RESOLUTION
# ============================================================


def test_black_hole_research_plan(resolution_database):

    result = resolve_entity_research_topics(
        1,
        resolution_database
    )

    plan = result["research_plan"]

    assert result["status"] == "research_plan_resolved"

    assert not result["review_required"]

    assert plan["summary"]["included_topic_count"] == 22

    assert {
        "event_horizons",
        "kerr_spacetime",
        "stellar_core_collapse",
    }.issubset(topic_keys(plan))

    assert topic_keys(
        plan,
        "excluded_topics"
    ) == {"equations_of_state"}

    assert not result["entity_properties_verified"]


def test_multiple_supported_classifications(
    resolution_database
):

    result = resolve_entity_research_topics(
        2,
        resolution_database
    )

    plan = result["research_plan"]

    assert plan["selected_classifications"] == [
        "Neutron star",
        "X-ray source",
    ]

    assert {
        "neutron_star_structure",
        "xray_detectors",
    }.issubset(topic_keys(plan))

    assert len(result["classification_claims"]) == 2


@pytest.mark.parametrize(
    "status",
    [
        "candidate",
        "unverified",
        "disputed",
        "rejected",
    ]
)
def test_unsupported_classifications_not_used(
    resolution_database,
    status
):

    with get_connection(resolution_database) as connection:

        connection.execute(
            """
            UPDATE classification_claims
            SET scientific_status = ?
            WHERE object_id = 3
            """,
            (status,)
        )

    result = resolve_entity_research_topics(
        3,
        resolution_database
    )

    assert result["status"] == (
        "no_supported_classifications"
    )

    assert result["research_plan"] is None

    assert result["review_required"]

    assert not result["classification_claims"]


def test_supported_claim_requiring_review(
    resolution_database
):

    result = resolve_entity_research_topics(
        4,
        resolution_database
    )

    assert result["status"] == "review_required"

    assert result["review_required"]

    assert result["classifications_pending_review"] == [
        "Spiral galaxy"
    ]

    assert result["research_plan"] is not None


def test_unresolved_entity_kind_requires_review(
    resolution_database
):

    with get_connection(resolution_database) as connection:

        connection.execute(
            """
            UPDATE astronomical_objects
            SET entity_kind_status = 'unresolved'
            WHERE object_id = 1
            """
        )

    result = resolve_entity_research_topics(
        1,
        resolution_database
    )

    assert result["review_required"]

    assert result["status"] == "review_required"


# ============================================================
# INPUT AND DATABASE ACCESS PROTECTION
# ============================================================


@pytest.mark.parametrize(
    "object_id",
    [None, True, False, 0, -1, 1.5, "1", 999999]
)
def test_invalid_entity_identifier(
    resolution_database,
    object_id
):

    with pytest.raises(ResearchResolutionError):

        resolve_entity_research_topics(
            object_id,
            resolution_database
        )


def test_missing_database_not_created(tmp_path):

    missing = tmp_path / "missing.db"

    with pytest.raises(ResearchResolutionError):

        resolve_entity_research_topics(
            1,
            missing
        )

    assert not missing.exists()


def test_database_connection_is_read_only(
    resolution_database
):

    with research_read_connection(
        resolution_database
    ) as connection:

        assert connection.execute(
            "PRAGMA query_only"
        ).fetchone()[0] == 1

        # Even disabling query_only must not permit
        # writes to a database opened with mode=ro.

        connection.execute("PRAGMA query_only = OFF")

        with pytest.raises(sqlite3.OperationalError):

            connection.execute(
                """
                UPDATE astronomical_objects
                SET canonical_name = 'Unauthorized change'
                WHERE object_id = 1
                """
            )


def test_repeated_resolution_is_deterministic(
    resolution_database
):

    first = resolve_entity_research_topics(
        1,
        resolution_database
    )

    second = resolve_entity_research_topics(
        1,
        resolution_database
    )

    assert first == second

    first["research_plan"]["included_topics"].clear()

    assert resolve_entity_research_topics(
        1,
        resolution_database
    ) == second


# ============================================================
# SCIENTIFIC DATABASE DRIFT DETECTION
# ============================================================


@pytest.mark.parametrize(
    "modification",
    [
        "mapping_action = 'exclude'",
        "applies_to_descendants = 0",
        "scientific_rationale = 'Changed rationale'",
    ]
)
def test_mapping_drift_rejected(
    resolution_database,
    modification
):

    with get_connection(resolution_database) as connection:

        connection.execute(
            f"""
            UPDATE classification_research_topics
            SET {modification}
            WHERE classification_id = (
                SELECT classification_id
                FROM classifications
                WHERE classification_name = 'Black hole'
            )
            AND topic_id = (
                SELECT topic_id
                FROM research_topics
                WHERE topic_key = 'event_horizons'
            )
            """
        )

    with pytest.raises(ResearchMappingRegistryError):

        resolve_entity_research_topics(
            1,
            resolution_database
        )


def test_missing_mapping_rejected(resolution_database):

    with get_connection(resolution_database) as connection:

        connection.execute(
            """
            DELETE FROM classification_research_topics
            WHERE (classification_id, topic_id) IN (
                SELECT classification_id, topic_id
                FROM classification_research_topics
                LIMIT 1
            )
            """
        )

    with pytest.raises(ResearchMappingRegistryError):

        resolve_entity_research_topics(
            1,
            resolution_database
        )


def test_missing_hierarchy_edge_rejected(
    resolution_database
):

    with get_connection(resolution_database) as connection:

        connection.execute(
            """
            DELETE FROM classification_hierarchy
            WHERE (
                child_classification_id,
                parent_classification_id
            ) IN (
                SELECT
                    child_classification_id,
                    parent_classification_id
                FROM classification_hierarchy
                LIMIT 1
            )
            """
        )

    with pytest.raises(
        ResearchResolutionError,
        match="Missing edges"
    ):

        resolve_entity_research_topics(
            1,
            resolution_database
        )


def test_unexpected_hierarchy_edge_rejected(
    resolution_database
):

    with get_connection(resolution_database) as connection:

        connection.execute(
            """
            INSERT INTO classification_hierarchy (
                child_classification_id,
                parent_classification_id
            )
            VALUES (
                (
                    SELECT classification_id
                    FROM classifications
                    WHERE classification_name = 'Black hole'
                ),
                (
                    SELECT classification_id
                    FROM classifications
                    WHERE classification_name = 'Galaxy'
                )
            )
            """
        )

    with pytest.raises(
        ResearchResolutionError,
        match="Unexpected edges"
    ):

        resolve_entity_research_topics(
            1,
            resolution_database
        )


def test_topic_identity_drift_rejected(
    resolution_database
):

    with get_connection(resolution_database) as connection:

        connection.execute(
            """
            UPDATE research_topics
            SET topic_name = 'Changed scientific topic'
            WHERE topic_key = 'event_horizons'
            """
        )

    with pytest.raises(
        ResearchResolutionError,
        match="topic identities or names"
    ):

        resolve_entity_research_topics(
            1,
            resolution_database
        )


def test_missing_migration_rejected(
    resolution_database
):

    with get_connection(resolution_database) as connection:

        connection.execute(
            """
            DELETE FROM schema_migrations
            WHERE version = '044'
            """
        )

    with pytest.raises(ResearchMappingRegistryError):

        resolve_entity_research_topics(
            1,
            resolution_database
        )

