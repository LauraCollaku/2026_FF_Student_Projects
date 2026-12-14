"""Transactional initialization of scientific research mappings."""

from .database import get_connection

from .research_mappings import (
    CLASSIFICATION_RESEARCH_MAPPINGS,
    get_research_mapping_summary,
)

from .research_mapping_catalogue import (
    RESEARCH_MAPPING_VERSION,
)


class ResearchMappingRegistryError(ValueError):
    """Invalid or inconsistent scientific mapping registry."""


# ============================================================
# EXPECTED SCIENTIFIC MAPPING REGISTRY
# ============================================================


def build_expected_mapping_registry():
    """Construct the expected scientific mapping records."""

    return {

        (
            classification,
            topic_key,
            action,
            inherited,
            rationale,
        )

        for classification, rules
        in CLASSIFICATION_RESEARCH_MAPPINGS.items()

        for topic_key, action, inherited, rationale
        in rules

    }


# ============================================================
# DATABASE REQUIREMENTS
# ============================================================


def require_mapping_schema(connection):
    """Require the scientific research mapping migrations."""

    versions = {

        row["version"]

        for row in connection.execute(
            "SELECT version FROM schema_migrations"
        )

    }

    required = {"043", "044"}

    missing = required - versions

    if missing:

        raise ResearchMappingRegistryError(
            "Missing required migrations: "
            + ", ".join(sorted(missing))
        )


def resolve_mapping_references(connection, expected):
    """Resolve classification and research topic identifiers."""

    classifications = {

        row["classification_name"]:
            row["classification_id"]

        for row in connection.execute(
            """
            SELECT
                classification_id,
                classification_name
            FROM classifications
            """
        )

    }

    topics = {

        row["topic_key"]: row["topic_id"]

        for row in connection.execute(
            """
            SELECT
                topic_id,
                topic_key
            FROM research_topics
            """
        )

    }

    required_classifications = {
        record[0]
        for record in expected
    }

    required_topics = {
        record[1]
        for record in expected
    }

    missing_classifications = (
        required_classifications - set(classifications)
    )

    missing_topics = (
        required_topics - set(topics)
    )

    if missing_classifications:

        raise ResearchMappingRegistryError(
            "Missing classification references: "
            + ", ".join(sorted(missing_classifications))
        )

    if missing_topics:

        raise ResearchMappingRegistryError(
            "Missing research topic references: "
            + ", ".join(sorted(missing_topics))
        )

    return classifications, topics


# ============================================================
# DATABASE REGISTRY RETRIEVAL
# ============================================================


def read_mapping_registry(connection):
    """Retrieve stored mappings using stable scientific keys."""

    rows = connection.execute(
        """
        SELECT
            c.classification_name,
            t.topic_key,
            m.mapping_action,
            m.applies_to_descendants,
            m.scientific_rationale

        FROM classification_research_topics AS m

        LEFT JOIN classifications AS c
            ON c.classification_id = m.classification_id

        LEFT JOIN research_topics AS t
            ON t.topic_id = m.topic_id
        """
    ).fetchall()

    records = set()

    for row in rows:

        if (
            row["classification_name"] is None
            or row["topic_key"] is None
        ):

            raise ResearchMappingRegistryError(
                "Orphaned scientific mapping detected."
            )

        record = (

            row["classification_name"],

            row["topic_key"],

            row["mapping_action"],

            row["applies_to_descendants"],

            row["scientific_rationale"],

        )

        if record in records:

            raise ResearchMappingRegistryError(
                "Duplicate scientific mapping detected."
            )

        records.add(record)

    return records


# ============================================================
# SCIENTIFIC REGISTRY VALIDATION
# ============================================================


def validate_mapping_records(actual, expected):
    """Require exact agreement with the scientific catalogue."""

    if actual == expected:

        return

    missing = expected - actual

    unexpected = actual - expected

    missing_identities = {

        (record[0], record[1])

        for record in missing

    }

    unexpected_identities = {

        (record[0], record[1])

        for record in unexpected

    }

    modified = (
        missing_identities & unexpected_identities
    )

    raise ResearchMappingRegistryError(

        "Scientific mapping registry differs from "
        "the expected catalogue. "

        f"Missing mappings: "
        f"{len(missing_identities - modified)}; "

        f"Unexpected mappings: "
        f"{len(unexpected_identities - modified)}; "

        f"Modified mappings: {len(modified)}."

    )


def build_registry_result(status):

    summary = get_research_mapping_summary()

    return {

        "status": status,

        "catalogue_version": RESEARCH_MAPPING_VERSION,

        "classification_count":
            summary["mapped_classification_count"],

        "topic_count":
            summary["mapped_topic_count"],

        "mapping_count":
            summary["mapping_count"],

        "inclusion_count":
            summary["inclusion_count"],

        "exclusion_count":
            summary["exclusion_count"],

        "inheritable_mapping_count":
            summary["inheritable_mapping_count"],

        "non_inheritable_mapping_count":
            summary["non_inheritable_mapping_count"],

    }


# ============================================================
# TRANSACTIONAL INITIALIZATION
# ============================================================


def initialize_research_mappings(database_path=None):
    """Initialize the complete mapping registry atomically."""

    expected = build_expected_mapping_registry()

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        require_mapping_schema(connection)

        classifications, topics = resolve_mapping_references(
            connection,
            expected
        )

        actual = read_mapping_registry(connection)

        if actual:

            validate_mapping_records(actual, expected)

            return build_registry_result(
                "already_initialized"
            )

        records = [

            (
                classifications[classification],
                topics[topic_key],
                action,
                inherited,
                rationale,
            )

            for (
                classification,
                topic_key,
                action,
                inherited,
                rationale,
            )

            in sorted(expected)

        ]

        connection.executemany(
            """
            INSERT INTO classification_research_topics (
                classification_id,
                topic_id,
                mapping_action,
                applies_to_descendants,
                scientific_rationale
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            records
        )

        actual = read_mapping_registry(connection)

        validate_mapping_records(actual, expected)

    return build_registry_result("initialized")


# ============================================================
# READ-ONLY REGISTRY VALIDATION
# ============================================================


def validate_research_mappings(database_path=None):
    """Validate stored mappings without changing their records."""

    expected = build_expected_mapping_registry()

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        require_mapping_schema(connection)

        resolve_mapping_references(
            connection,
            expected
        )

        actual = read_mapping_registry(connection)

        validate_mapping_records(actual, expected)

    result = build_registry_result("validated")

    result["valid"] = True

    return result

