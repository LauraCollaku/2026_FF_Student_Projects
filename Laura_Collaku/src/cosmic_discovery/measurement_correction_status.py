"""Scientific correction relationship reassessment."""

from .database import get_connection

from .measurements import (
    validate_positive_id,
    validate_text,
)


CORRECTION_STATUSES = frozenset({
    "active",
    "disputed",
    "withdrawn",
    "rejected",
})


CURRENT_CORRECTION_STATUSES = frozenset({
    "active",
    "disputed",
})


def validate_correction_status(status):
    """Validate a scientific correction status."""

    status = validate_text(
        status,
        "correction_status",
        required=True
    )

    if status not in CORRECTION_STATUSES:

        raise ValueError(
            f"Unknown correction status: {status}"
        )

    return status


def correction_status_available(connection):
    """Detect migration 026 infrastructure."""

    count = connection.execute(
        """
        SELECT COUNT(*)
        FROM sqlite_master
        WHERE (
            type = 'table'
            AND name = 'measurement_correction_status_history'
        )
        OR (
            type = 'view'
            AND name IN (
                'measurement_correction_current_status',
                'current_measurement_corrections'
            )
        )
        """
    ).fetchone()[0]

    return count == 3


def require_correction_status_schema(connection):
    """Require correction reassessment infrastructure."""

    if not correction_status_available(connection):

        raise RuntimeError(
            "Correction reassessment requires migration 026"
        )


def _get_status(connection, correction_id):
    """Retrieve correction status inside an existing transaction."""

    row = connection.execute(
        """
        SELECT *
        FROM measurement_correction_current_status
        WHERE correction_id = ?
        """,
        (correction_id,)
    ).fetchone()

    if row is None:

        raise ValueError(
            f"Unknown measurement correction: {correction_id}"
        )

    result = dict(row)

    result["currently_eligible"] = (
        result["current_status"]
        in CURRENT_CORRECTION_STATUSES
    )

    result["requires_scientific_warning"] = (
        result["current_status"] == "disputed"
    )

    return result


def get_correction_status(
    correction_id,
    database_path=None,
):
    """Retrieve the current scientific correction status."""

    correction_id = validate_positive_id(
        correction_id,
        "correction_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        require_correction_status_schema(connection)

        return _get_status(
            connection,
            correction_id
        )


def get_correction_status_history(
    correction_id,
    database_path=None,
):
    """Retrieve the complete correction assessment history."""

    correction_id = validate_positive_id(
        correction_id,
        "correction_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        require_correction_status_schema(connection)

        _get_status(connection, correction_id)

        rows = connection.execute(
            """
            SELECT *
            FROM measurement_correction_status_history
            WHERE correction_id = ?
            ORDER BY status_event_id
            """,
            (correction_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def assess_measurement_correction(
    correction_id,
    new_status,
    assessment_reason,
    assessed_by,
    *,
    source_url=None,
    bibcode=None,
    doi=None,
    database_path=None,
):
    """Record a scientific correction reassessment."""

    correction_id = validate_positive_id(
        correction_id,
        "correction_id"
    )

    new_status = validate_correction_status(
        new_status
    )

    assessment_reason = validate_text(
        assessment_reason,
        "assessment_reason",
        required=True
    )

    assessed_by = validate_text(
        assessed_by,
        "assessed_by",
        required=True
    )

    source_url = validate_text(source_url, "source_url")

    bibcode = validate_text(bibcode, "bibcode")

    doi = validate_text(doi, "doi")

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        require_correction_status_schema(connection)

        current = _get_status(
            connection,
            correction_id
        )

        previous_status = current["current_status"]

        if previous_status == new_status:

            raise ValueError(
                f"Correction already has status: {new_status}"
            )

        cursor = connection.execute(
            """
            INSERT INTO measurement_correction_status_history (
                correction_id,
                previous_status,
                new_status,
                assessment_reason,
                assessed_by,
                source_url,
                bibcode,
                doi
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                correction_id,
                previous_status,
                new_status,
                assessment_reason,
                assessed_by,
                source_url,
                bibcode,
                doi
            )
        )

        result = _get_status(
            connection,
            correction_id
        )

        if (
            result["current_status"] != new_status
            or result["status_event_id"] != cursor.lastrowid
        ):

            raise RuntimeError(
                "Correction reassessment was not established"
            )

        return result
