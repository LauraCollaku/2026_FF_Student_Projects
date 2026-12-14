"""Scientific measurement correction and lineage management."""

from .database import get_connection

from .measurements import (
    validate_positive_id,
    validate_text,
    MEASUREMENT_SELECT,
)


CORRECTION_TYPES = frozenset({
    "corrected_by",
    "superseded_by",
    "recalibrated_by",
    "reanalyzed_by",
})


CORRECTION_DIRECTIONS = frozenset({
    "incoming",
    "outgoing",
    "both",
})


def validate_correction_type(correction_type):
    """Validate a scientific correction relationship type."""

    correction_type = validate_text(
        correction_type,
        "correction_type",
        required=True
    )

    if correction_type not in CORRECTION_TYPES:

        raise ValueError(
            f"Unknown correction type: {correction_type}"
        )

    return correction_type


def measurement_corrections_available(connection):
    """Check whether correction infrastructure exists."""

    row = connection.execute(
        """
        SELECT 1

        FROM sqlite_master

        WHERE type = 'table'

          AND name = 'measurement_corrections'
        """
    ).fetchone()

    return row is not None


def require_measurement_corrections_schema(connection):
    """Require migration 025 correction infrastructure."""

    if not measurement_corrections_available(connection):

        raise RuntimeError(
            "Scientific measurement corrections require migration 025"
        )


def _require_measurement(connection, measurement_id):
    """Retrieve a measurement identity inside an existing transaction."""

    row = connection.execute(
        """
        SELECT
            measurement_id,
            object_id,
            quantity_id

        FROM physical_measurements

        WHERE measurement_id = ?
        """,
        (measurement_id,)
    ).fetchone()

    if row is None:

        raise ValueError(
            f"Unknown measurement: {measurement_id}"
        )

    return row


def add_measurement_correction(
    original_measurement_id,
    replacement_measurement_id,
    correction_type,
    correction_reason,
    recorded_by,
    *,
    source_url=None,
    bibcode=None,
    doi=None,
    database_path=None,
):
    """Record a scientifically compatible correction relationship."""

    original_measurement_id = validate_positive_id(
        original_measurement_id,
        "original_measurement_id"
    )

    replacement_measurement_id = validate_positive_id(
        replacement_measurement_id,
        "replacement_measurement_id"
    )

    if original_measurement_id == replacement_measurement_id:

        raise ValueError(
            "A measurement cannot correct itself"
        )

    correction_type = validate_correction_type(
        correction_type
    )

    correction_reason = validate_text(
        correction_reason,
        "correction_reason",
        required=True
    )

    recorded_by = validate_text(
        recorded_by,
        "recorded_by",
        required=True
    )

    source_url = validate_text(
        source_url,
        "source_url"
    )

    bibcode = validate_text(
        bibcode,
        "bibcode"
    )

    doi = validate_text(
        doi,
        "doi"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        require_measurement_corrections_schema(connection)

        original = _require_measurement(
            connection,
            original_measurement_id
        )

        replacement = _require_measurement(
            connection,
            replacement_measurement_id
        )

        if original["object_id"] != replacement["object_id"]:

            raise ValueError(
                "Correction measurements must belong "
                "to the same astronomical entity"
            )

        if original["quantity_id"] != replacement["quantity_id"]:

            raise ValueError(
                "Correction measurements must describe "
                "the same physical quantity"
            )

        existing = connection.execute(
            """
            SELECT correction_id

            FROM measurement_corrections

            WHERE original_measurement_id = ?

              AND replacement_measurement_id = ?

              AND correction_type = ?
            """,
            (
                original_measurement_id,
                replacement_measurement_id,
                correction_type
            )
        ).fetchone()

        if existing is not None:

            raise ValueError(
                "Scientific correction relationship already exists"
            )

        cursor = connection.execute(
            """
            INSERT INTO measurement_corrections (

                original_measurement_id,

                replacement_measurement_id,

                object_id,

                quantity_id,

                correction_type,

                correction_reason,

                recorded_by,

                source_url,

                bibcode,

                doi

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                original_measurement_id,
                replacement_measurement_id,
                original["object_id"],
                original["quantity_id"],
                correction_type,
                correction_reason,
                recorded_by,
                source_url,
                bibcode,
                doi
            )
        )

        return cursor.lastrowid


def get_measurement_correction(
    correction_id,
    database_path=None,
):
    """Retrieve an individual scientific correction record."""

    correction_id = validate_positive_id(
        correction_id,
        "correction_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        require_measurement_corrections_schema(connection)

        row = connection.execute(
            """
            SELECT *

            FROM measurement_corrections

            WHERE correction_id = ?
            """,
            (correction_id,)
        ).fetchone()

        if row is None:

            raise ValueError(
                f"Unknown measurement correction: {correction_id}"
            )

        return dict(row)


def get_measurement_corrections(
    measurement_id,
    direction="both",
    database_path=None,
):
    """Retrieve incoming, outgoing or all direct corrections."""

    measurement_id = validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    direction = validate_text(
        direction,
        "direction",
        required=True
    )

    if direction not in CORRECTION_DIRECTIONS:

        raise ValueError(
            f"Unknown correction direction: {direction}"
        )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        require_measurement_corrections_schema(connection)

        _require_measurement(
            connection,
            measurement_id
        )

        query = """
            SELECT *

            FROM measurement_corrections
        """

        if direction == "outgoing":

            query += """
                WHERE original_measurement_id = ?
            """

            parameters = (measurement_id,)

        elif direction == "incoming":

            query += """
                WHERE replacement_measurement_id = ?
            """

            parameters = (measurement_id,)

        else:

            query += """
                WHERE original_measurement_id = ?

                   OR replacement_measurement_id = ?
            """

            parameters = (
                measurement_id,
                measurement_id
            )

        query += " ORDER BY correction_id"

        rows = connection.execute(
            query,
            parameters
        ).fetchall()

        return [dict(row) for row in rows]


def get_measurement_lineage(
    measurement_id,
    database_path=None,
    *,
    max_measurements=1000,
    max_corrections=5000,
):
    """Retrieve the connected scientific measurement lineage.

    Traverses relationships in both directions while preserving
    their original scientific orientation.

    Raises an error rather than silently truncating the lineage
    when configured resource limits are exceeded.
    """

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

    lineage_cte = """
        WITH RECURSIVE lineage(measurement_id) AS (

            SELECT ?

            UNION

            SELECT c.replacement_measurement_id

            FROM measurement_corrections AS c

            JOIN lineage AS l

                ON c.original_measurement_id =
                   l.measurement_id

            UNION

            SELECT c.original_measurement_id

            FROM measurement_corrections AS c

            JOIN lineage AS l

                ON c.replacement_measurement_id =
                   l.measurement_id

            LIMIT ?

        )
    """

    parameters = (
        measurement_id,
        max_measurements + 1
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        require_measurement_corrections_schema(connection)

        root = _require_measurement(
            connection,
            measurement_id
        )

        measurement_count = connection.execute(
            lineage_cte + """
                SELECT COUNT(*)

                FROM lineage
            """,
            parameters
        ).fetchone()[0]

        if measurement_count > max_measurements:

            raise ValueError(
                "Measurement lineage exceeds max_measurements"
            )

        measurement_rows = connection.execute(
            lineage_cte
            + MEASUREMENT_SELECT
            + """
                WHERE m.measurement_id IN (

                    SELECT measurement_id

                    FROM lineage

                )

                ORDER BY m.measurement_id
            """,
            parameters
        ).fetchall()

        correction_rows = connection.execute(
            lineage_cte + """
                SELECT c.*

                FROM measurement_corrections AS c

                WHERE c.original_measurement_id IN (

                    SELECT measurement_id

                    FROM lineage

                )

                AND c.replacement_measurement_id IN (

                    SELECT measurement_id

                    FROM lineage

                )

                ORDER BY c.correction_id

                LIMIT ?
            """,
            parameters + (max_corrections + 1,)
        ).fetchall()

        if len(correction_rows) > max_corrections:

            raise ValueError(
                "Measurement lineage exceeds max_corrections"
            )

        measurements = [
            dict(row)
            for row in measurement_rows
        ]

        corrections = [
            dict(row)
            for row in correction_rows
        ]

        return {
            "root_measurement_id": measurement_id,
            "object_id": root["object_id"],
            "quantity_id": root["quantity_id"],
            "measurement_count": len(measurements),
            "correction_count": len(corrections),
            "measurements": measurements,
            "corrections": corrections,
        }
