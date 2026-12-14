"""Scientific publication registration and retrieval."""

import re
from contextlib import nullcontext

from datetime import date

from .database import get_connection

from .measurements import (
    validate_positive_id,
    validate_text,
)


PUBLICATION_TYPES = frozenset({
    "journal_article",
    "review_article",
    "preprint",
    "textbook",
    "conference_paper",
    "catalogue",
    "technical_report",
    "thesis",
    "institutional_resource",
})


PEER_REVIEW_STATUSES = frozenset({
    "unknown",
    "peer_reviewed",
    "not_peer_reviewed",
    "not_applicable",
})


IDENTIFIER_TYPES = frozenset({
    "doi",
    "bibcode",
    "arxiv",
    "isbn",
    "url",
    "other",
})


def normalize_publication_identifier(
    identifier_type,
    identifier_value,
):

    identifier_type = validate_text(
        identifier_type,
        "identifier_type",
        required=True
    ).lower()

    identifier_value = validate_text(
        identifier_value,
        "identifier_value",
        required=True
    )

    if identifier_type not in IDENTIFIER_TYPES:

        raise ValueError(
            f"Unknown identifier type: {identifier_type}"
        )

    if identifier_type == "doi":

        identifier_value = re.sub(
            r"^(https?://(?:dx\.)?doi\.org/|doi:\s*)",
            "",
            identifier_value,
            flags=re.IGNORECASE
        ).strip().lower()

        if not re.fullmatch(
            r"10\.\d{4,9}/\S+",
            identifier_value
        ):

            raise ValueError("Invalid DOI format")

    elif identifier_type == "arxiv":

        identifier_value = re.sub(
            r"^(https?://arxiv\.org/abs/|arxiv:\s*)",
            "",
            identifier_value,
            flags=re.IGNORECASE
        ).strip()

        if not identifier_value:

            raise ValueError("Empty arXiv identifier")

    elif identifier_type == "isbn":

        identifier_value = re.sub(
            r"[\s-]",
            "",
            identifier_value
        ).upper()

        if not re.fullmatch(
            r"(?:\d{9}[\dX]|\d{13})",
            identifier_value
        ):

            raise ValueError("Invalid ISBN format")

    elif identifier_type == "bibcode":

        if len(identifier_value) != 19:

            raise ValueError(
                "Bibcode must contain 19 characters"
            )

    elif identifier_type == "url":

        if not re.fullmatch(
            r"https?://[^\s/]+(?:/\S*)?",
            identifier_value,
            flags=re.IGNORECASE
        ):

            raise ValueError("Invalid publication URL")

    return identifier_type, identifier_value


def require_publication(connection, publication_id):

    row = connection.execute(
        """
        SELECT *
        FROM scientific_publications
        WHERE publication_id = ?
        """,
        (publication_id,)
    ).fetchone()

    if row is None:

        raise ValueError(
            f"Unknown publication: {publication_id}"
        )

    return dict(row)


def register_publication(
    title,
    publication_type,
    *,
    publication_year=None,
    publication_date=None,
    journal_name=None,
    publisher=None,
    volume=None,
    issue=None,
    pages=None,
    abstract=None,
    peer_review_status="unknown",
    identifiers=None,
    authors=None,
    database_path=None,
    connection=None,
):

    title = validate_text(
        title,
        "title",
        required=True
    )

    if publication_type not in PUBLICATION_TYPES:

        raise ValueError("Unknown publication type")

    if peer_review_status not in PEER_REVIEW_STATUSES:

        raise ValueError("Unknown peer-review status")

    if publication_year is not None:

        if (
            isinstance(publication_year, bool)
            or not isinstance(publication_year, int)
            or not 1 <= publication_year <= 9999
        ):

            raise ValueError("Invalid publication year")

    publication_date = validate_text(
        publication_date,
        "publication_date"
    )

    if publication_date is not None:

        parsed_date = date.fromisoformat(
            publication_date
        )

        if (
            publication_year is not None
            and publication_year != parsed_date.year
        ):

            raise ValueError(
                "Publication date and year disagree"
            )

        publication_year = parsed_date.year

        publication_date = parsed_date.isoformat()

    metadata = [

        validate_text(value, field)

        for field, value in [

            ("journal_name", journal_name),
            ("publisher", publisher),
            ("volume", volume),
            ("issue", issue),
            ("pages", pages),
            ("abstract", abstract),

        ]
    ]

    normalized_identifiers = []

    for identifier_type, value in identifiers or []:

        normalized_identifiers.append(
            normalize_publication_identifier(
                identifier_type,
                value
            )
        )

    normalized_identifiers = list(
        dict.fromkeys(normalized_identifiers)
    )

    normalized_authors = []

    for author in authors or []:

        if not isinstance(author, dict):

            raise ValueError(
                "Authors must be dictionaries"
            )

        normalized_authors.append({

            "author_name": validate_text(
                author.get("author_name"),
                "author_name",
                required=True
            ),

            "orcid": validate_text(
                author.get("orcid"),
                "orcid"
            ),

            "affiliation": validate_text(
                author.get("affiliation"),
                "affiliation"
            ),

        })

    if connection is not None:

        if database_path is not None:
            raise ValueError(
                "Specify a connection or database path, not both"
            )

        if not connection.in_transaction:
            raise ValueError(
                "External connection requires an active transaction"
            )

        manager = nullcontext(connection)

    else:

        manager = get_connection(database_path)

    with manager as connection:

        if not connection.in_transaction:

            connection.execute("BEGIN IMMEDIATE")

        for identifier_type, value in normalized_identifiers:

            existing = connection.execute(
                """
                SELECT publication_id
                FROM publication_identifiers
                WHERE identifier_type = ?
                  AND identifier_value = ?
                """,
                (identifier_type, value)
            ).fetchone()

            if existing is not None:

                raise ValueError(
                    "Publication identifier already registered: "
                    f"{identifier_type}:{value}"
                )

        cursor = connection.execute(
            """
            INSERT INTO scientific_publications (
                title,
                publication_type,
                publication_year,
                publication_date,
                journal_name,
                publisher,
                volume,
                issue,
                pages,
                abstract,
                peer_review_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                publication_type,
                publication_year,
                publication_date,
                *metadata,
                peer_review_status
            )
        )

        publication_id = cursor.lastrowid

        connection.executemany(
            """
            INSERT INTO publication_identifiers (
                publication_id,
                identifier_type,
                identifier_value
            )
            VALUES (?, ?, ?)
            """,
            [
                (publication_id, kind, value)
                for kind, value in normalized_identifiers
            ]
        )

        connection.executemany(
            """
            INSERT INTO publication_authors (
                publication_id,
                author_position,
                author_name,
                orcid,
                affiliation
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (
                    publication_id,
                    position,
                    author["author_name"],
                    author["orcid"],
                    author["affiliation"]
                )
                for position, author in enumerate(
                    normalized_authors,
                    start=1
                )
            ]
        )

        return publication_id


def _build_publication_profile(
    connection,
    publication_id,
):

    publication = require_publication(
        connection,
        publication_id
    )

    publication["identifiers"] = [

        dict(row)

        for row in connection.execute(
            """
            SELECT *
            FROM publication_identifiers
            WHERE publication_id = ?
            ORDER BY publication_identifier_id
            """,
            (publication_id,)
        )

    ]

    publication["authors"] = [

        dict(row)

        for row in connection.execute(
            """
            SELECT *
            FROM publication_authors
            WHERE publication_id = ?
            ORDER BY author_position
            """,
            (publication_id,)
        )

    ]

    return publication


def get_publication(
    publication_id,
    database_path=None,
):

    validate_positive_id(
        publication_id,
        "publication_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        return _build_publication_profile(
            connection,
            publication_id
        )


def find_publication_by_identifier(
    identifier_type,
    identifier_value,
    database_path=None,
):

    identifier_type, identifier_value = (
        normalize_publication_identifier(
            identifier_type,
            identifier_value
        )
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        row = connection.execute(
            """
            SELECT publication_id
            FROM publication_identifiers
            WHERE identifier_type = ?
              AND identifier_value = ?
            """,
            (
                identifier_type,
                identifier_value
            )
        ).fetchone()

        if row is None:

            return None

        return _build_publication_profile(
            connection,
            row["publication_id"]
        )
