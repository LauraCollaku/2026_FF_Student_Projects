"""Precise scientific source locations."""

from datetime import date

from .database import get_connection

from .measurements import (
    validate_positive_id,
    validate_text,
)

from .publications import (
    require_publication,
    normalize_publication_identifier,
)


CITATION_LOCATOR_TYPES = frozenset({
    "whole_publication",
    "page",
    "section",
    "table",
    "figure",
    "equation",
    "appendix",
    "dataset",
    "supplement",
    "paragraph",
    "other",
})


def require_citation(connection, citation_id):

    row = connection.execute(
        """
        SELECT *
        FROM scientific_citations
        WHERE citation_id = ?
        """,
        (citation_id,)
    ).fetchone()

    if row is None:

        raise ValueError(
            f"Unknown citation: {citation_id}"
        )

    return dict(row)


def add_scientific_citation(
    publication_id,
    locator_type,
    locator_value,
    evidence_summary,
    recorded_by,
    *,
    source_url=None,
    source_version=None,
    accessed_on=None,
    database_path=None,
):

    validate_positive_id(
        publication_id,
        "publication_id"
    )

    if locator_type not in CITATION_LOCATOR_TYPES:

        raise ValueError("Unknown citation locator type")

    locator_value = validate_text(
        locator_value,
        "locator_value",
        required=True
    )

    evidence_summary = validate_text(
        evidence_summary,
        "evidence_summary",
        required=True
    )

    recorded_by = validate_text(
        recorded_by,
        "recorded_by",
        required=True
    )

    source_version = validate_text(
        source_version,
        "source_version"
    )

    if source_url is not None:

        _, source_url = normalize_publication_identifier(
            "url",
            source_url
        )

    if accessed_on is not None:

        accessed_on = date.fromisoformat(
            accessed_on
        ).isoformat()

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        require_publication(
            connection,
            publication_id
        )

        cursor = connection.execute(
            """
            INSERT INTO scientific_citations (
                publication_id,
                locator_type,
                locator_value,
                evidence_summary,
                source_url,
                source_version,
                accessed_on,
                recorded_by
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                publication_id,
                locator_type,
                locator_value,
                evidence_summary,
                source_url,
                source_version,
                accessed_on,
                recorded_by
            )
        )

        return cursor.lastrowid


def get_scientific_citation(
    citation_id,
    database_path=None,
):

    validate_positive_id(
        citation_id,
        "citation_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        citation = require_citation(
            connection,
            citation_id
        )

        citation["publication"] = require_publication(
            connection,
            citation["publication_id"]
        )

        return citation


def get_publication_citations(
    publication_id,
    database_path=None,
):

    validate_positive_id(
        publication_id,
        "publication_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        require_publication(
            connection,
            publication_id
        )

        return [

            dict(row)

            for row in connection.execute(
                """
                SELECT *
                FROM scientific_citations
                WHERE publication_id = ?
                ORDER BY citation_id
                """,
                (publication_id,)
            )

        ]
