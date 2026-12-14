"""Transactional initialization of the scientific research registry."""

from .database import get_connection

from .research_catalogue import (
    RESEARCH_CATALOGUE_VERSION,
    RESEARCH_DOMAINS,
    RESEARCH_TOPICS,
    RESEARCH_TOPIC_GROUPS,
    build_research_catalogue,
)


class ResearchRegistryError(ValueError):
    """Inconsistent or incompatible scientific research registry."""


# ============================================================
# EXPECTED REGISTRY CONTENT
# ============================================================


def build_expected_registry():
    """Construct the expected scientific registry content."""

    topics = build_research_catalogue(
        RESEARCH_TOPIC_GROUPS,
        RESEARCH_DOMAINS
    )

    if topics != RESEARCH_TOPICS:

        raise ResearchRegistryError(
            "Unified research catalogue is inconsistent."
        )

    return {

        "domains": {

            (key, name, description)

            for key, (name, description)
            in RESEARCH_DOMAINS.items()

        },

        "topics": {

            (key, definition[0], definition[1])

            for key, definition in topics.items()

        },

        "connections": {

            (topic_key, domain_key)

            for topic_key, definition in topics.items()

            for domain_key in definition[2]

        },

        "keywords": {

            (topic_key, keyword)

            for topic_key, definition in topics.items()

            for keyword in definition[3]

        },

    }


# ============================================================
# DATABASE REGISTRY INSPECTION
# ============================================================


def read_registry(connection):
    """Read scientific registry content using stable catalogue keys."""

    queries = {

        "domains": """
            SELECT
                domain_key,
                domain_name,
                description
            FROM research_domains
        """,

        "topics": """
            SELECT
                topic_key,
                topic_name,
                description
            FROM research_topics
        """,

        "connections": """
            SELECT
                topic.topic_key,
                domain.domain_key

            FROM research_topic_domains AS link

            JOIN research_topics AS topic
                ON topic.topic_id = link.topic_id

            JOIN research_domains AS domain
                ON domain.domain_id = link.domain_id
        """,

        "keywords": """
            SELECT
                topic.topic_key,
                keyword.keyword

            FROM research_topic_keywords AS keyword

            JOIN research_topics AS topic
                ON topic.topic_id = keyword.topic_id
        """,

    }

    return {

        key: {
            tuple(row)
            for row in connection.execute(query)
        }

        for key, query in queries.items()

    }


# ============================================================
# REGISTRY CONSISTENCY VALIDATION
# ============================================================


def validate_registry(connection, expected):
    """Require exact agreement with the scientific catalogue."""

    actual = read_registry(connection)

    for category, expected_rows in expected.items():

        actual_rows = actual[category]

        missing = expected_rows - actual_rows

        unexpected = actual_rows - expected_rows

        if missing or unexpected:

            raise ResearchRegistryError(
                f"Registry mismatch in {category}: "
                f"{len(missing)} missing records, "
                f"{len(unexpected)} unexpected records. "
                "Explicit scientific registry reconciliation "
                "is required."
            )

    return {

        category: len(rows)

        for category, rows in actual.items()

    }


# ============================================================
# TRANSACTIONAL REGISTRY INITIALIZATION
# ============================================================


def initialize_research_registry(database_path=None):
    """Initialize or validate the complete research registry."""

    expected = build_expected_registry()

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        migration = connection.execute(
            """
            SELECT version

            FROM schema_migrations

            WHERE version = '043'
            """
        ).fetchone()

        if migration is None:

            raise ResearchRegistryError(
                "Migration 043 must be applied before "
                "initializing the scientific research registry."
            )

        existing = read_registry(connection)

        if any(existing.values()):

            counts = validate_registry(
                connection,
                expected
            )

            return {

                "status": "already_initialized",

                "catalogue_version":
                    RESEARCH_CATALOGUE_VERSION,

                **counts,

            }

        # Register scientific domains.

        connection.executemany(
            """
            INSERT INTO research_domains (
                domain_key,
                domain_name,
                description
            )
            VALUES (?, ?, ?)
            """,
            sorted(expected["domains"])
        )

        # Register reusable scientific research topics.

        connection.executemany(
            """
            INSERT INTO research_topics (
                topic_key,
                topic_name,
                description
            )
            VALUES (?, ?, ?)
            """,
            sorted(expected["topics"])
        )

        # Resolve persistent database identifiers.

        domain_ids = {

            row["domain_key"]: row["domain_id"]

            for row in connection.execute(
                """
                SELECT domain_key, domain_id
                FROM research_domains
                """
            )

        }

        topic_ids = {

            row["topic_key"]: row["topic_id"]

            for row in connection.execute(
                """
                SELECT topic_key, topic_id
                FROM research_topics
                """
            )

        }

        # Register interdisciplinary relationships.

        connection.executemany(
            """
            INSERT INTO research_topic_domains (
                topic_id,
                domain_id
            )
            VALUES (?, ?)
            """,
            [

                (
                    topic_ids[topic_key],
                    domain_ids[domain_key]
                )

                for topic_key, domain_key
                in sorted(expected["connections"])

            ]
        )

        # Register scientific literature search keywords.

        connection.executemany(
            """
            INSERT INTO research_topic_keywords (
                topic_id,
                keyword
            )
            VALUES (?, ?)
            """,
            [

                (
                    topic_ids[topic_key],
                    keyword
                )

                for topic_key, keyword
                in sorted(expected["keywords"])

            ]
        )

        # Verify all scientific content before committing.

        counts = validate_registry(
            connection,
            expected
        )

        return {

            "status": "initialized",

            "catalogue_version":
                RESEARCH_CATALOGUE_VERSION,

            **counts,

        }


# ============================================================
# PUBLIC REGISTRY VALIDATION
# ============================================================


def validate_research_registry(database_path=None):
    """Validate the stored registry without modifying it."""

    expected = build_expected_registry()

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        counts = validate_registry(
            connection,
            expected
        )

        return {

            "valid": True,

            "catalogue_version":
                RESEARCH_CATALOGUE_VERSION,

            **counts,

        }

