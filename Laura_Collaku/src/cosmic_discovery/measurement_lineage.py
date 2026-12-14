"""Status-aware scientific measurement lineage retrieval."""

from .database import get_connection

from .measurements import (
    MEASUREMENT_SELECT,
    validate_positive_id,
    validate_text,
)

from .measurement_status import (
    require_measurement_status_schema,
)

from .measurement_correction_status import (
    require_correction_status_schema,
)


LINEAGE_MODES = frozenset({
    "current",
    "historical",
})


def get_scientific_measurement_lineage(
    measurement_id,
    database_path=None,
    *,
    mode="current",
    max_measurements=1000,
    max_corrections=5000,
):
    """Retrieve a status-aware connected measurement lineage."""

    measurement_id = validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    max_measurements = validate_positive_id(
        max_measurements,
        "max_measurements"
    )

    max_corrections = validate_positive_id(
        max_corrections,
        "max_corrections"
    )

    mode = validate_text(
        mode,
        "lineage_mode",
        required=True
    )

    if mode not in LINEAGE_MODES:

        raise ValueError(
            f"Unknown lineage mode: {mode}"
        )

    # These SQL fragments are fixed internal constants,
    # never arbitrary user-provided SQL.

    status_filter = (
        "WHERE s.current_status IN ('active', 'disputed')"
        if mode == "current"
        else ""
    )

    lineage_cte = f"""
        WITH RECURSIVE

        eligible_corrections AS (

            SELECT
                c.*,
                s.current_status,
                s.status_event_id,
                s.assessment_reason,
                s.assessed_by,
                s.assessed_at,
                s.source_url AS assessment_source_url,
                s.bibcode AS assessment_bibcode,
                s.doi AS assessment_doi

            FROM measurement_corrections AS c

            JOIN measurement_correction_current_status AS s
                ON s.correction_id = c.correction_id

            {status_filter}

        ),

        lineage(measurement_id) AS (

            SELECT ?

            UNION

            SELECT c.replacement_measurement_id
            FROM eligible_corrections AS c
            JOIN lineage AS l
                ON c.original_measurement_id = l.measurement_id

            UNION

            SELECT c.original_measurement_id
            FROM eligible_corrections AS c
            JOIN lineage AS l
                ON c.replacement_measurement_id = l.measurement_id

            LIMIT ?

        )
    """

    parameters = (
        measurement_id,
        max_measurements + 1
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        require_measurement_status_schema(connection)

        require_correction_status_schema(connection)

        root = connection.execute(
            """
            SELECT object_id, quantity_id
            FROM physical_measurements
            WHERE measurement_id = ?
            """,
            (measurement_id,)
        ).fetchone()

        if root is None:

            raise ValueError(
                f"Unknown measurement: {measurement_id}"
            )

        count = connection.execute(
            lineage_cte + """
                SELECT COUNT(*) FROM lineage
            """,
            parameters
        ).fetchone()[0]

        if count > max_measurements:

            raise ValueError(
                "Measurement lineage exceeds max_measurements"
            )

        measurement_rows = connection.execute(
            lineage_cte
            + MEASUREMENT_SELECT
            + """
                WHERE m.measurement_id IN (
                    SELECT measurement_id FROM lineage
                )
                ORDER BY m.measurement_id
            """,
            parameters
        ).fetchall()

        status_rows = connection.execute(
            lineage_cte + """
                SELECT *
                FROM measurement_current_status
                WHERE measurement_id IN (
                    SELECT measurement_id FROM lineage
                )
            """,
            parameters
        ).fetchall()

        statuses = {
            row["measurement_id"]: dict(row)
            for row in status_rows
        }

        measurements = []

        for row in measurement_rows:

            measurement = dict(row)

            status = statuses[measurement["measurement_id"]]

            status["preference_eligible"] = (
                status["current_status"]
                in {"active", "disputed"}
            )

            status["requires_scientific_warning"] = (
                status["current_status"] == "disputed"
            )

            measurement["scientific_status"] = status

            measurements.append(measurement)

        correction_rows = connection.execute(
            lineage_cte + """
                SELECT *
                FROM eligible_corrections
                WHERE original_measurement_id IN (
                    SELECT measurement_id FROM lineage
                )
                AND replacement_measurement_id IN (
                    SELECT measurement_id FROM lineage
                )
                ORDER BY correction_id
                LIMIT ?
            """,
            parameters + (max_corrections + 1,)
        ).fetchall()

        if len(correction_rows) > max_corrections:

            raise ValueError(
                "Measurement lineage exceeds max_corrections"
            )

        corrections = []

        for row in correction_rows:

            correction = dict(row)

            correction["currently_eligible"] = (
                correction["current_status"]
                in {"active", "disputed"}
            )

            correction["requires_scientific_warning"] = (
                correction["current_status"] == "disputed"
            )

            corrections.append(correction)

        return {
            "root_measurement_id": measurement_id,
            "object_id": root["object_id"],
            "quantity_id": root["quantity_id"],
            "mode": mode,
            "measurement_count": len(measurements),
            "correction_count": len(corrections),
            "measurements": measurements,
            "corrections": corrections,
        }
