"""Citation-based scientific measurement evidence."""

from .database import get_connection

from .measurements import (
    validate_positive_id,
    validate_text,
)

from .scientific_citations import require_citation


EVIDENCE_ROLES = frozenset({
    "supporting",
    "contradicting",
    "contextual",
})

EVIDENCE_STATUSES = frozenset({
    "unverified",
    "verified",
    "disputed",
    "rejected",
})


def _require_measurement(connection, measurement_id):

    row = connection.execute(
        """
        SELECT measurement_id
        FROM physical_measurements
        WHERE measurement_id = ?
        """,
        (measurement_id,)
    ).fetchone()

    if row is None:

        raise ValueError("Unknown measurement")


def _get_evidence(connection, evidence_id):

    row = connection.execute(
        """
        SELECT *
        FROM measurement_scientific_evidence
        WHERE evidence_id = ?
        """,
        (evidence_id,)
    ).fetchone()

    if row is None:

        raise ValueError("Unknown measurement evidence")

    result = dict(row)

    for field in (
        "currently_verified",
        "requires_scientific_warning"
    ):

        result[field] = bool(result[field])

    return result


def add_measurement_evidence(
    measurement_id,
    citation_id,
    evidence_role,
    evidence_explanation,
    recorded_by,
    *,
    database_path=None,
):

    validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    validate_positive_id(
        citation_id,
        "citation_id"
    )

    if evidence_role not in EVIDENCE_ROLES:

        raise ValueError("Unknown evidence role")

    evidence_explanation = validate_text(
        evidence_explanation,
        "evidence_explanation",
        required=True
    )

    recorded_by = validate_text(
        recorded_by,
        "recorded_by",
        required=True
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        _require_measurement(
            connection,
            measurement_id
        )

        require_citation(
            connection,
            citation_id
        )

        cursor = connection.execute(
            """
            INSERT INTO measurement_citation_evidence (
                measurement_id,
                citation_id,
                evidence_role,
                evidence_explanation,
                recorded_by
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                measurement_id,
                citation_id,
                evidence_role,
                evidence_explanation,
                recorded_by
            )
        )

        return cursor.lastrowid


def assess_measurement_evidence(
    evidence_id,
    new_status,
    assessment_reason,
    assessed_by,
    *,
    database_path=None,
):

    validate_positive_id(
        evidence_id,
        "evidence_id"
    )

    if new_status not in EVIDENCE_STATUSES:

        raise ValueError("Unknown evidence status")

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

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        previous = _get_evidence(
            connection,
            evidence_id
        )

        if previous["assessment_status"] == new_status:

            raise ValueError(
                "Evidence already has this status"
            )

        if (
            new_status == "verified"
            and previous["publication_status"]
            != "source_inspected"
        ):

            raise ValueError(
                "Publication has not been inspected"
            )

        connection.execute(
            """
            INSERT INTO measurement_evidence_assessments (
                evidence_id,
                previous_status,
                new_status,
                assessment_reason,
                assessed_by
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                evidence_id,
                previous["assessment_status"],
                new_status,
                assessment_reason,
                assessed_by
            )
        )

        return _get_evidence(
            connection,
            evidence_id
        )


def get_measurement_evidence(
    measurement_id,
    database_path=None,
):

    validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        _require_measurement(
            connection,
            measurement_id
        )

        ids = connection.execute(
            """
            SELECT evidence_id
            FROM measurement_citation_evidence
            WHERE measurement_id = ?
            ORDER BY evidence_id
            """,
            (measurement_id,)
        ).fetchall()

        return [

            _get_evidence(
                connection,
                row["evidence_id"]
            )

            for row in ids

        ]


def get_measurement_evidence_history(
    evidence_id,
    database_path=None,
):

    validate_positive_id(
        evidence_id,
        "evidence_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        _get_evidence(
            connection,
            evidence_id
        )

        return [

            dict(row)

            for row in connection.execute(
                """
                SELECT *
                FROM measurement_evidence_assessments
                WHERE evidence_id = ?
                ORDER BY assessment_id
                """,
                (evidence_id,)
            )

        ]
