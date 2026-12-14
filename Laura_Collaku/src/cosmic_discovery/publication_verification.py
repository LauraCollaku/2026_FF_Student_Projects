"""Auditable scientific publication verification."""

from .database import get_connection

from .measurements import (
    validate_positive_id,
    validate_text,
)

from .publications import require_publication


PUBLICATION_VERIFICATION_STATUSES = frozenset({
    "unverified",
    "metadata_verified",
    "source_inspected",
    "disputed",
    "retracted",
})


def _get_status(connection, publication_id):

    require_publication(
        connection,
        publication_id
    )

    row = connection.execute(
        """
        SELECT *
        FROM publication_current_status
        WHERE publication_id = ?
        """,
        (publication_id,)
    ).fetchone()

    result = dict(row)

    result["requires_scientific_warning"] = (
        result["current_status"]
        in {"disputed", "retracted"}
    )

    return result


def get_publication_status(
    publication_id,
    database_path=None,
):

    validate_positive_id(
        publication_id,
        "publication_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        return _get_status(
            connection,
            publication_id
        )


def get_publication_verification_history(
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
                FROM publication_verification_history
                WHERE publication_id = ?
                ORDER BY verification_id
                """,
                (publication_id,)
            )

        ]


def assess_publication(
    publication_id,
    new_status,
    verification_reason,
    verified_by,
    *,
    verification_url=None,
    database_path=None,
):

    validate_positive_id(
        publication_id,
        "publication_id"
    )

    if new_status not in PUBLICATION_VERIFICATION_STATUSES:

        raise ValueError(
            "Unknown publication verification status"
        )

    verification_reason = validate_text(
        verification_reason,
        "verification_reason",
        required=True
    )

    verified_by = validate_text(
        verified_by,
        "verified_by",
        required=True
    )

    verification_url = validate_text(
        verification_url,
        "verification_url"
    )

    if (
        new_status in {
            "metadata_verified",
            "source_inspected",
            "retracted"
        }
        and verification_url is None
    ):

        raise ValueError(
            "A verification source is required"
        )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        previous = _get_status(
            connection,
            publication_id
        )

        if previous["current_status"] == new_status:

            raise ValueError(
                "Publication already has this status"
            )

        cursor = connection.execute(
            """
            INSERT INTO publication_verification_history (
                publication_id,
                previous_status,
                new_status,
                verification_reason,
                verified_by,
                verification_url
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                publication_id,
                previous["current_status"],
                new_status,
                verification_reason,
                verified_by,
                verification_url
            )
        )

        result = _get_status(
            connection,
            publication_id
        )

        if (
            result["current_status"] != new_status
            or result["verification_id"] != cursor.lastrowid
        ):

            raise RuntimeError(
                "Publication verification inconsistency"
            )

        return result
