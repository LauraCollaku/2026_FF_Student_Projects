"""Scientific measurement status and reassessment management."""

from .database import get_connection

from .measurements import (
    validate_positive_id,
    validate_text,
)


MEASUREMENT_STATUSES = frozenset({
    "active",
    "disputed",
    "superseded",
    "invalidated",
    "retracted",
})


PREFERENCE_ELIGIBLE_STATUSES = frozenset({
    "active",
    "disputed",
})


def validate_measurement_status(status):
    """Validate a scientific measurement status."""

    status = validate_text(
        status,
        "measurement_status",
        required=True
    )

    if status not in MEASUREMENT_STATUSES:

        raise ValueError(
            f"Unknown measurement status: {status}"
        )

    return status


def measurement_status_available(connection):
    """Check whether scientific status infrastructure exists."""

    row = connection.execute(
        """
        SELECT COUNT(*)

        FROM sqlite_master

        WHERE
            (
                type = 'table'
                AND name = 'measurement_status_history'
            )

            OR

            (
                type = 'view'
                AND name = 'measurement_current_status'
            )
        """
    ).fetchone()

    return row[0] == 2


def require_measurement_status_schema(connection):
    """Require migration 024 scientific status infrastructure."""

    if not measurement_status_available(connection):

        raise RuntimeError(
            "Scientific measurement status requires migration 024"
        )


def get_measurement_status(
    measurement_id,
    database_path=None,
):
    """Retrieve the current scientific status of a measurement."""

    measurement_id = validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        require_measurement_status_schema(connection)

        row = connection.execute(
            """
            SELECT *

            FROM measurement_current_status

            WHERE measurement_id = ?
            """,
            (measurement_id,)
        ).fetchone()

        if row is None:

            raise ValueError(
                f"Unknown measurement: {measurement_id}"
            )

        result = dict(row)

        result["preference_eligible"] = (
            result["current_status"]
            in PREFERENCE_ELIGIBLE_STATUSES
        )

        result["requires_scientific_warning"] = (
            result["current_status"] == "disputed"
        )

        return result


def get_measurement_status_history(
    measurement_id,
    database_path=None,
):
    """Retrieve the complete scientific reassessment history."""

    measurement_id = validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        require_measurement_status_schema(connection)

        exists = connection.execute(
            """
            SELECT 1

            FROM physical_measurements

            WHERE measurement_id = ?
            """,
            (measurement_id,)
        ).fetchone()

        if exists is None:

            raise ValueError(
                f"Unknown measurement: {measurement_id}"
            )

        rows = connection.execute(
            """
            SELECT *

            FROM measurement_status_history

            WHERE measurement_id = ?

            ORDER BY status_event_id
            """,
            (measurement_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def assess_measurement(
    measurement_id,
    new_status,
    assessment_reason,
    assessed_by,
    *,
    source_url=None,
    database_path=None,
):
    """Record a scientific reassessment without altering the measurement."""

    measurement_id = validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    new_status = validate_measurement_status(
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

    source_url = validate_text(
        source_url,
        "source_url"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        require_measurement_status_schema(connection)

        current = connection.execute(
            """
            SELECT *

            FROM measurement_current_status

            WHERE measurement_id = ?
            """,
            (measurement_id,)
        ).fetchone()

        if current is None:

            raise ValueError(
                f"Unknown measurement: {measurement_id}"
            )

        previous_status = current["current_status"]

        if previous_status == new_status:

            raise ValueError(
                f"Measurement already has status: {new_status}"
            )

        cursor = connection.execute(
            """
            INSERT INTO measurement_status_history (

                measurement_id,

                previous_status,

                new_status,

                assessment_reason,

                assessed_by,

                source_url

            )

            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                measurement_id,
                previous_status,
                new_status,
                assessment_reason,
                assessed_by,
                source_url
            )
        )

        status_event_id = cursor.lastrowid

        updated = connection.execute(
            """
            SELECT *

            FROM measurement_current_status

            WHERE measurement_id = ?
            """,
            (measurement_id,)
        ).fetchone()

        if (
            updated is None
            or updated["current_status"] != new_status
            or updated["status_event_id"] != status_event_id
        ):

            raise RuntimeError(
                "Scientific reassessment was not established"
            )

        if new_status not in PREFERENCE_ELIGIBLE_STATUSES:

            remaining_preference = connection.execute(
                """
                SELECT 1

                FROM preferred_measurements

                WHERE measurement_id = ?
                """,
                (measurement_id,)
            ).fetchone()

            if remaining_preference is not None:

                raise RuntimeError(
                    "Ineligible scientific preference was not withdrawn"
                )

        result = dict(updated)

        result["preference_eligible"] = (
            new_status in PREFERENCE_ELIGIBLE_STATUSES
        )

        result["requires_scientific_warning"] = (
            new_status == "disputed"
        )

        return result
