"""Database-connected scientific research topic resolution."""

import sqlite3

from contextlib import contextmanager, closing
from pathlib import Path

from .database import DATABASE_PATH

from .taxonomy_catalogue import (
    CLASSIFICATION_HIERARCHY,
    TAXONOMY_VERSION,
)

from .classification_selection import (
    get_supported_classifications,
)

from .research_catalogue import RESEARCH_TOPICS

from .research_mapping_catalogue import (
    RESEARCH_MAPPING_VERSION,
)

from .research_mappings import (
    VALID_CLASSIFICATIONS,
)

from .research_mapping_initializer import (
    require_mapping_schema,
    build_expected_mapping_registry,
    read_mapping_registry,
    validate_mapping_records,
)

from .research_inheritance import (
    resolve_topic_rules,
)


class ResearchResolutionError(ValueError):
    """Invalid database-connected research resolution."""


# ============================================================
# READ-ONLY DATABASE ACCESS
# ============================================================


@contextmanager
def research_read_connection(database_path=None):
    """Open a consistent, read-only scientific database snapshot."""

    path = Path(
        DATABASE_PATH
        if database_path is None
        else database_path
    ).resolve()

    if not path.is_file():

        raise ResearchResolutionError(
            f"Scientific database does not exist: {path}"
        )

    uri = path.as_uri() + "?mode=ro"

    with closing(
        sqlite3.connect(uri, uri=True)
    ) as connection:

        connection.row_factory = sqlite3.Row

        connection.execute("PRAGMA foreign_keys = ON")

        connection.execute("PRAGMA query_only = ON")

        connection.execute("BEGIN")

        yield connection


# ============================================================
# TAXONOMY RETRIEVAL AND VALIDATION
# ============================================================


def load_research_taxonomy(connection):
    """Retrieve and validate the stored scientific hierarchy."""

    classifications = {

        row["classification_id"]:
            row["classification_name"]

        for row in connection.execute(
            """
            SELECT
                classification_id,
                classification_name
            FROM classifications
            """
        )

    }

    missing = (
        VALID_CLASSIFICATIONS
        - set(classifications.values())
    )

    if missing:

        raise ResearchResolutionError(
            "Missing scientific classifications: "
            + ", ".join(sorted(missing))
        )

    actual_edges = set()

    for row in connection.execute(
        """
        SELECT
            child_classification_id,
            parent_classification_id
        FROM classification_hierarchy
        """
    ):

        child = classifications.get(
            row["child_classification_id"]
        )

        parent = classifications.get(
            row["parent_classification_id"]
        )

        if child is None or parent is None:

            raise ResearchResolutionError(
                "Orphaned classification hierarchy edge."
            )

        # Ignore separate legacy classifications, but
        # reject unexpected connections to our taxonomy.

        if (
            child in VALID_CLASSIFICATIONS
            or parent in VALID_CLASSIFICATIONS
        ):

            actual_edges.add(
                (child, parent)
            )

    expected_edges = {

        (edge["child"], edge["parent"])

        for edge in CLASSIFICATION_HIERARCHY

    }

    if actual_edges != expected_edges:

        missing_edges = expected_edges - actual_edges

        unexpected_edges = actual_edges - expected_edges

        raise ResearchResolutionError(

            "Stored scientific hierarchy differs "
            "from the taxonomy catalogue. "

            f"Missing edges: {len(missing_edges)}; "

            f"Unexpected edges: {len(unexpected_edges)}."

        )

    return [

        {
            "child": child,
            "parent": parent,
        }

        for child, parent in sorted(actual_edges)

    ]


# ============================================================
# SCIENTIFIC MAPPING RETRIEVAL
# ============================================================


def load_research_mapping_snapshot(connection):
    """Retrieve validated scientific mappings from SQLite."""

    require_mapping_schema(connection)

    expected = build_expected_mapping_registry()

    actual = read_mapping_registry(connection)

    validate_mapping_records(actual, expected)

    mappings = {

        classification: []

        for classification in VALID_CLASSIFICATIONS

    }

    for (
        classification,
        topic_key,
        action,
        inherited,
        rationale,
    ) in sorted(actual):

        mappings[classification].append(
            (
                topic_key,
                action,
                inherited,
                rationale,
            )
        )

    return {

        classification: tuple(rules)

        for classification, rules in mappings.items()

    }


# ============================================================
# RESEARCH TOPIC METADATA
# ============================================================


def load_topic_names(connection):
    """Retrieve and validate registered research topic names."""

    names = {

        row["topic_key"]: row["topic_name"]

        for row in connection.execute(
            """
            SELECT
                topic_key,
                topic_name
            FROM research_topics
            """
        )

    }

    expected = {

        topic_key: definition[0]

        for topic_key, definition in RESEARCH_TOPICS.items()

    }

    if names != expected:

        raise ResearchResolutionError(
            "Stored research topic identities or names "
            "differ from the research catalogue."
        )

    return names


# ============================================================
# CONSISTENT SCIENTIFIC SNAPSHOT
# ============================================================


def load_resolution_snapshot(connection):
    """Load all inputs within a single database transaction."""

    mappings = load_research_mapping_snapshot(
        connection
    )

    hierarchy = load_research_taxonomy(
        connection
    )

    topic_names = load_topic_names(
        connection
    )

    return mappings, hierarchy, topic_names


def resolve_snapshot(
    classifications,
    mappings,
    hierarchy,
    topic_names
):
    """Resolve scientific topics using stored database records."""

    result = resolve_topic_rules(
        classifications,
        mappings,
        hierarchy
    )

    result["catalogue_version"] = (
        RESEARCH_MAPPING_VERSION
    )

    result["taxonomy_version"] = TAXONOMY_VERSION

    result["data_source"] = "scientific_database"

    result["scientific_scope"] = (
        "classification_based_research"
    )

    result["entity_properties_verified"] = False

    for bucket in (
        "included_topics",
        "excluded_topics",
        "conflicting_topics",
    ):

        for topic in result[bucket]:

            topic["topic_name"] = topic_names[
                topic["topic_key"]
            ]

    return result


# ============================================================
# CLASSIFICATION-BASED DATABASE INTERFACE
# ============================================================


def resolve_database_research_topics(
    classifications,
    database_path=None
):
    """Resolve classification research topics from SQLite."""

    with research_read_connection(
        database_path
    ) as connection:

        mappings, hierarchy, topic_names = (
            load_resolution_snapshot(connection)
        )

        return resolve_snapshot(
            classifications,
            mappings,
            hierarchy,
            topic_names
        )


# ============================================================
# ENTITY-SPECIFIC RESEARCH RESOLUTION
# ============================================================


def resolve_entity_research_topics(
    object_id,
    database_path=None
):
    """Generate a classification-based research plan for an entity."""

    if (
        type(object_id) is not int
        or object_id <= 0
    ):

        raise ResearchResolutionError(
            "Object ID must be a positive integer."
        )

    with research_read_connection(
        database_path
    ) as connection:

        entity = connection.execute(
            """
            SELECT
                object_id,
                canonical_name,
                object_type,
                entity_kind,
                entity_kind_status
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        if entity is None:

            raise ResearchResolutionError(
                f"Unknown astronomical entity: {object_id}"
            )

        mappings, hierarchy, topic_names = (
            load_resolution_snapshot(connection)
        )

        supported = get_supported_classifications(
            connection,
            object_id
        )

        classifications = sorted({

            claim["classification_name"]

            for claim in supported

        })

        pending_review = [

            claim["classification_name"]

            for claim in supported

            if claim["review_required"]

        ]

        if not classifications:

            return {

                "entity": dict(entity),

                "status": "no_supported_classifications",

                "classification_claims": [],

                "research_plan": None,

                "review_required": True,

                "entity_properties_verified": False,

            }

        research_plan = resolve_snapshot(
            classifications,
            mappings,
            hierarchy,
            topic_names
        )

        review_required = (

            bool(pending_review)

            or research_plan["summary"][
                "review_required"
            ]

            or entity["entity_kind_status"] != "resolved"

        )

        return {

            "entity": dict(entity),

            "status": (
                "review_required"
                if review_required
                else "research_plan_resolved"
            ),

            "classification_claims": supported,

            "classifications_pending_review":
                sorted(set(pending_review)),

            "research_plan": research_plan,

            "review_required": review_required,

            "entity_properties_verified": False,

        }

