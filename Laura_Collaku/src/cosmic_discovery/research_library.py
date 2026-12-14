"""Read-only scientific research library retrieval."""

import json

from .research_resolution import research_read_connection


RESEARCH_LIBRARY_VERSION = "1.0.0"

VALID_SCOPES = frozenset({
    "scientific_foundations",
    "classification_context",
    "entity_specific",
})

VALID_SCREENING_STATUSES = frozenset({
    "complete_lexical_match",
    "partial_lexical_match",
    "no_lexical_match",
})


class ResearchLibraryError(ValueError):
    """Invalid scientific research library operation."""


# ============================================================
# SCIENTIFIC LIBRARY VALIDATION
# ============================================================


def validate_library_parameters(
    object_id,
    topic_key,
    scope,
    screening_status,
    limit,
    offset
):

    if type(object_id) is not int or object_id <= 0:

        raise ResearchLibraryError(
            "Object ID must be a positive integer."
        )

    if topic_key is not None:

        if (
            not isinstance(topic_key, str)
            or not topic_key.strip()
            or topic_key != topic_key.strip()
        ):

            raise ResearchLibraryError(
                "Invalid research topic key."
            )

    if scope is not None:

        if (
            not isinstance(scope, str)
            or scope not in VALID_SCOPES
        ):

            raise ResearchLibraryError(
                "Unknown research scope."
            )

    if screening_status is not None:

        if (
            not isinstance(screening_status, str)
            or screening_status not in VALID_SCREENING_STATUSES
        ):

            raise ResearchLibraryError(
                "Unknown publication screening status."
            )

    if type(limit) is not int or not 1 <= limit <= 500:

        raise ResearchLibraryError(
            "Limit must be an integer from 1 to 500."
        )

    if type(offset) is not int or offset < 0:

        raise ResearchLibraryError(
            "Offset must be a non-negative integer."
        )


# ============================================================
# DATABASE REQUIREMENTS
# ============================================================


def require_library_schema(connection):

    migration = connection.execute(
        """
        SELECT 1
        FROM schema_migrations
        WHERE version = '045'
        """
    ).fetchone()

    if migration is None:

        raise ResearchLibraryError(
            "Migration 045 is required."
        )


def require_library_entity(connection, object_id):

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

        raise ResearchLibraryError(
            f"Unknown astronomical entity: {object_id}"
        )

    return dict(entity)


# ============================================================
# SCIENTIFIC LIBRARY RELATIONSHIPS
# ============================================================


LIBRARY_JOINS = """
    FROM specialized_literature_screenings AS screening

    JOIN specialized_literature_results AS result
        ON result.result_id = screening.result_id

    JOIN specialized_literature_searches AS search
        ON search.search_id = result.search_id

    JOIN scientific_publications AS publication
        ON publication.publication_id = result.publication_id

    JOIN research_topics AS topic
        ON topic.topic_id = screening.topic_id
"""


def build_library_filters(
    object_id,
    topic_key,
    scope,
    screening_status
):

    conditions = ["search.object_id = ?"]

    parameters = [object_id]

    for column, value in (

        ("topic.topic_key", topic_key),

        ("screening.research_scope", scope),

        ("screening.screening_status", screening_status),

    ):

        if value is not None:

            conditions.append(f"{column} = ?")

            parameters.append(value)

    return (

        " WHERE " + " AND ".join(conditions),

        parameters,

    )


# ============================================================
# SCIENTIFIC COVERAGE STATISTICS
# ============================================================


def build_library_summary(connection, where, parameters):

    totals = connection.execute(

        """
        SELECT
            COUNT(*) AS assessment_count,
            COUNT(DISTINCT result.publication_id)
                AS unique_publication_count,
            COUNT(DISTINCT result.result_id)
                AS search_result_count,
            COUNT(DISTINCT search.search_id)
                AS search_count,
            COUNT(DISTINCT topic.topic_id)
                AS research_topic_count
        """

        + LIBRARY_JOINS
        + where,

        parameters

    ).fetchone()

    summary = dict(totals)

    coverage = connection.execute(

        """
        SELECT
            screening.research_scope,
            screening.screening_status,
            COUNT(*) AS assessment_count
        """

        + LIBRARY_JOINS
        + where

        + """
        GROUP BY
            screening.research_scope,
            screening.screening_status

        ORDER BY
            screening.research_scope,
            screening.screening_status
        """,

        parameters

    ).fetchall()

    summary["coverage_by_scope"] = {

        scope: {

            status: 0

            for status in sorted(VALID_SCREENING_STATUSES)

        }

        for scope in sorted(VALID_SCOPES)

    }

    for row in coverage:

        summary["coverage_by_scope"][
            row["research_scope"]
        ][
            row["screening_status"]
        ] = row["assessment_count"]

    return summary


# ============================================================
# SCIENTIFIC PUBLICATION RETRIEVAL
# ============================================================


def retrieve_library_entries(
    connection,
    where,
    parameters,
    limit,
    offset
):

    rows = connection.execute(

        """
        SELECT

            publication.publication_id,

            publication.title AS registered_title,

            publication.peer_review_status
                AS registered_peer_review_status,

            result.result_id,

            result.result_position,

            result.provider_identifier,

            result.versioned_identifier,

            result.raw_metadata,

            search.search_id,

            search.provider,

            search.query_key,

            search.search_query,

            search.retrieved_at,

            topic.topic_key,

            topic.topic_name,

            screening.screening_id,

            screening.strategy_key,

            screening.screening_version,

            screening.research_scope,

            screening.screening_status,

            screening.strategy_snapshot,

            screening.assessment

        """

        + LIBRARY_JOINS
        + where

        + """
        ORDER BY
            search.search_id,
            result.result_position,
            screening.screening_id

        LIMIT ? OFFSET ?
        """,

        [*parameters, limit, offset]

    ).fetchall()

    entries = []

    for row in rows:

        entry = dict(row)

        for field in (

            "raw_metadata",

            "strategy_snapshot",

            "assessment",

        ):

            entry[field] = json.loads(entry[field])

        # Search and lexical screening alone cannot
        # establish verified scientific evidence.

        entry["scientifically_verified"] = False

        entry["evidence_status"] = (
            "not_established_by_search_screening"
        )

        entries.append(entry)

    return entries


# ============================================================
# PUBLIC SCIENTIFIC RESEARCH LIBRARY
# ============================================================


def get_entity_research_library(
    object_id,
    *,
    topic_key=None,
    scope=None,
    screening_status=None,
    limit=100,
    offset=0,
    database_path=None
):
    """Retrieve scoped scientific literature candidates.

    Each entry represents a publication-strategy assessment,
    not necessarily a unique bibliographic publication.

    Counts describe all matching assessments, independently
    of the current pagination limit.
    """

    validate_library_parameters(

        object_id,

        topic_key,

        scope,

        screening_status,

        limit,

        offset,

    )

    with research_read_connection(
        database_path
    ) as connection:

        require_library_schema(connection)

        entity = require_library_entity(
            connection,
            object_id
        )

        if topic_key is not None:

            exists = connection.execute(
                """
                SELECT 1
                FROM research_topics
                WHERE topic_key = ?
                """,
                (topic_key,)
            ).fetchone()

            if exists is None:

                raise ResearchLibraryError(
                    f"Unknown research topic: {topic_key}"
                )

        where, parameters = build_library_filters(

            object_id,

            topic_key,

            scope,

            screening_status,

        )

        summary = build_library_summary(

            connection,

            where,

            parameters,

        )

        entries = retrieve_library_entries(

            connection,

            where,

            parameters,

            limit,

            offset,

        )

    has_more = (

        offset + len(entries)
        < summary["assessment_count"]

    )

    return {

        "library_version": RESEARCH_LIBRARY_VERSION,

        "entity": entity,

        "filters": {

            "topic_key": topic_key,

            "scope": scope,

            "screening_status": screening_status,

        },

        "summary": summary,

        "pagination": {

            "limit": limit,

            "offset": offset,

            "returned_count": len(entries),

            "has_more": has_more,

            "next_offset": (
                offset + len(entries)
                if has_more
                else None
            ),

        },

        "entries": entries,

        "scientifically_verified": False,

    }

