"""Scientific classification claims, evidence and assessments."""

from .database import get_connection
from .classification_selection import (
    synchronize_accepted_classifications,
    determine_primary_classification
)
from .taxonomy import (
    validate_classification_id,
    ensure_classification_exists,
    validate_required_text
)


SCIENTIFIC_STATUSES = frozenset({
    "unverified",
    "candidate",
    "supported",
    "disputed",
    "rejected"
})


EVIDENCE_ROLES = frozenset({
    "supporting",
    "contradicting",
    "neutral"
})


# ============================================================
# VALIDATION
# ============================================================


def validate_positive_id(value, field_name):
    """Validate a positive integer database identifier."""

    if (
        isinstance(value, bool)
        or not isinstance(value, int)
        or value <= 0
    ):
        raise ValueError(
            f"{field_name} must be a positive integer."
        )

    return value


def validate_scientific_status(status):
    """Validate a scientific classification status."""

    if (
        not isinstance(status, str)
        or status not in SCIENTIFIC_STATUSES
    ):
        raise ValueError(
            "Invalid scientific classification status."
        )

    return status


def validate_evidence_role(role):
    """Validate the scientific role of evidence."""

    if (
        not isinstance(role, str)
        or role not in EVIDENCE_ROLES
    ):
        raise ValueError(
            "Invalid classification evidence role."
        )

    return role


def validate_optional_text(value, field_name):
    """Normalize an optional text field."""

    if value is None:
        return None

    if not isinstance(value, str):
        raise ValueError(
            f"{field_name} must be a string or None."
        )

    return value.strip() or None


def ensure_object_exists(connection, object_id):
    """Ensure that an astronomical entity exists."""

    validate_positive_id(object_id, "Object ID")

    row = connection.execute(
        """
        SELECT *
        FROM astronomical_objects
        WHERE object_id = ?
        """,
        (object_id,)
    ).fetchone()

    if row is None:
        raise ValueError(
            f"Astronomical object {object_id} does not exist."
        )

    return row


def ensure_claim_exists(connection, claim_id):
    """Ensure that a scientific classification claim exists."""

    validate_positive_id(claim_id, "Claim ID")

    row = connection.execute(
        """
        SELECT *
        FROM classification_claims
        WHERE claim_id = ?
        """,
        (claim_id,)
    ).fetchone()

    if row is None:
        raise ValueError(
            f"Classification claim {claim_id} does not exist."
        )

    return row


def normalize_claim_row(row):
    """Convert a database row into a classification claim."""

    result = dict(row)

    result["review_required"] = bool(
        result["review_required"]
    )

    return result


# ============================================================
# CLASSIFICATION CLAIM MANAGEMENT
# ============================================================


def propose_classification(
    object_id,
    classification_id,
    notes=None,
    database_path=None
):
    """Propose a scientific classification for an entity.

    Every new claim begins as unverified.

    Repeated proposals return the existing claim ID without
    changing its scientific status or original notes.
    """

    validate_positive_id(object_id, "Object ID")

    validate_classification_id(classification_id)

    notes = validate_optional_text(notes, "Notes")

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        ensure_object_exists(
            connection,
            object_id
        )

        classification = ensure_classification_exists(
            connection,
            classification_id
        )

        if classification["classification_dimension"] is None:

            raise ValueError(
                "Classification must belong to the "
                "scientific taxonomy."
            )

        existing = connection.execute(
            """
            SELECT claim_id

            FROM classification_claims

            WHERE object_id = ?

              AND classification_id = ?
            """,
            (
                object_id,
                classification_id
            )
        ).fetchone()

        if existing is not None:

            return existing["claim_id"]

        cursor = connection.execute(
            """
            INSERT INTO classification_claims (
                object_id,
                classification_id,
                notes
            )

            VALUES (?, ?, ?)
            """,
            (
                object_id,
                classification_id,
                notes
            )
        )

        return cursor.lastrowid


def get_classification_claim(
    claim_id,
    database_path=None
):
    """Retrieve a classification claim by its identifier."""

    validate_positive_id(claim_id, "Claim ID")

    with get_connection(database_path) as connection:

        row = connection.execute(
            """
            SELECT

                claim.*,

                object.canonical_name,

                classification.classification_name,

                classification.classification_group,

                classification.classification_dimension,

                classification.description
                    AS classification_description

            FROM classification_claims AS claim

            JOIN astronomical_objects AS object

                ON object.object_id = claim.object_id

            JOIN classifications AS classification

                ON classification.classification_id
                = claim.classification_id

            WHERE claim.claim_id = ?
            """,
            (claim_id,)
        ).fetchone()

        if row is None:
            return None

        return normalize_claim_row(row)


def get_object_classification_claims(
    object_id,
    scientific_status=None,
    database_path=None
):
    """Retrieve scientific classification claims for an entity."""

    validate_positive_id(object_id, "Object ID")

    query = """
        SELECT

            claim.*,

            classification.classification_name,

            classification.classification_group,

            classification.classification_dimension,

            classification.description
                AS classification_description

        FROM classification_claims AS claim

        JOIN classifications AS classification

            ON classification.classification_id
            = claim.classification_id

        WHERE claim.object_id = ?
    """

    parameters = [object_id]

    if scientific_status is not None:

        validate_scientific_status(scientific_status)

        query += """
            AND claim.scientific_status = ?
        """

        parameters.append(scientific_status)

    query += """
        ORDER BY
            classification.classification_name,
            claim.claim_id
    """

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        ensure_object_exists(
            connection,
            object_id
        )

        rows = connection.execute(
            query,
            parameters
        ).fetchall()

        return [
            normalize_claim_row(row)
            for row in rows
        ]


def get_claims_requiring_review(database_path=None):
    """Retrieve classification claims requiring reassessment."""

    with get_connection(database_path) as connection:

        rows = connection.execute(
            """
            SELECT

                claim.*,

                object.canonical_name,

                classification.classification_name,

                classification.classification_dimension

            FROM classification_claims AS claim

            JOIN astronomical_objects AS object

                ON object.object_id = claim.object_id

            JOIN classifications AS classification

                ON classification.classification_id
                = claim.classification_id

            WHERE claim.review_required = 1

            ORDER BY
                object.canonical_name,
                classification.classification_name,
                claim.claim_id
            """
        ).fetchall()

        return [
            normalize_claim_row(row)
            for row in rows
        ]
# ============================================================
# SCIENTIFIC EVIDENCE MANAGEMENT
# ============================================================


def add_classification_evidence(
    claim_id,
    source_name,
    evidence_description,
    evidence_role,
    source_url=None,
    bibcode=None,
    database_path=None
):
    """Register scientific evidence for a classification claim.

    Identical evidence is stored only once.

    New contradictory evidence may trigger a review flag,
    but does not automatically change scientific status.
    """

    validate_positive_id(claim_id, "Claim ID")

    source_name = validate_required_text(
        source_name,
        "Source name"
    )

    evidence_description = validate_required_text(
        evidence_description,
        "Evidence description"
    )

    evidence_role = validate_evidence_role(
        evidence_role
    )

    source_url = validate_optional_text(
        source_url,
        "Source URL"
    )

    bibcode = validate_optional_text(
        bibcode,
        "Bibcode"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        ensure_claim_exists(
            connection,
            claim_id
        )

        existing = connection.execute(
            """
            SELECT evidence_id

            FROM classification_evidence

            WHERE claim_id = ?

              AND source_name = ?

              AND source_url IS ?

              AND bibcode IS ?

              AND evidence_description = ?

              AND evidence_role = ?
            """,
            (
                claim_id,
                source_name,
                source_url,
                bibcode,
                evidence_description,
                evidence_role
            )
        ).fetchone()

        if existing is not None:

            return existing["evidence_id"]

        cursor = connection.execute(
            """
            INSERT INTO classification_evidence (
                claim_id,
                source_name,
                source_url,
                bibcode,
                evidence_description,
                evidence_role
            )

            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                claim_id,
                source_name,
                source_url,
                bibcode,
                evidence_description,
                evidence_role
            )
        )

        return cursor.lastrowid


def get_classification_evidence(
    claim_id,
    evidence_role=None,
    database_path=None
):
    """Retrieve evidence associated with a classification."""

    validate_positive_id(claim_id, "Claim ID")

    query = """
        SELECT *

        FROM classification_evidence

        WHERE claim_id = ?
    """

    parameters = [claim_id]

    if evidence_role is not None:

        validate_evidence_role(evidence_role)

        query += """
            AND evidence_role = ?
        """

        parameters.append(evidence_role)

    query += """
        ORDER BY evidence_id
    """

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        ensure_claim_exists(
            connection,
            claim_id
        )

        rows = connection.execute(
            query,
            parameters
        ).fetchall()

        return [
            dict(row)
            for row in rows
        ]


def get_classification_evidence_by_id(
    evidence_id,
    database_path=None
):
    """Retrieve an individual scientific evidence record."""

    validate_positive_id(
        evidence_id,
        "Evidence ID"
    )

    with get_connection(database_path) as connection:

        row = connection.execute(
            """
            SELECT *

            FROM classification_evidence

            WHERE evidence_id = ?
            """,
            (evidence_id,)
        ).fetchone()

        if row is None:
            return None

        return dict(row)


def get_classification_evidence_summary(
    claim_id,
    database_path=None
):
    """Summarize evidence without assigning confidence scores."""

    validate_positive_id(claim_id, "Claim ID")

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        claim = ensure_claim_exists(
            connection,
            claim_id
        )

        rows = connection.execute(
            """
            SELECT
                evidence_role,
                COUNT(*) AS evidence_count

            FROM classification_evidence

            WHERE claim_id = ?

            GROUP BY evidence_role
            """,
            (claim_id,)
        ).fetchall()

        counts = {
            "supporting": 0,
            "contradicting": 0,
            "neutral": 0
        }

        for row in rows:

            counts[row["evidence_role"]] = (
                row["evidence_count"]
            )

        return {
            "claim_id": claim_id,

            "scientific_status":
                claim["scientific_status"],

            "review_required":
                bool(claim["review_required"]),

            "total_evidence":
                sum(counts.values()),

            "supporting_count":
                counts["supporting"],

            "contradicting_count":
                counts["contradicting"],

            "neutral_count":
                counts["neutral"],

            "has_conflicting_evidence": (
                counts["supporting"] > 0
                and counts["contradicting"] > 0
            )
        }
# ============================================================
# SCIENTIFIC ASSESSMENT VALIDATION
# ============================================================


def validate_assessment_evidence_ids(evidence_ids):
    """Validate and deduplicate assessment evidence IDs."""

    if evidence_ids is None:
        return []

    if not isinstance(evidence_ids, (list, tuple)):
        raise ValueError(
            "Evidence IDs must be a list or tuple."
        )

    validated = []

    for evidence_id in evidence_ids:

        validate_positive_id(
            evidence_id,
            "Evidence ID"
        )

        if evidence_id not in validated:

            validated.append(evidence_id)

    return validated


def validate_assessment_evidence(
    connection,
    claim_id,
    new_status,
    evidence_ids
):
    """Validate evidence ownership and assessment requirements."""

    evidence = []

    for evidence_id in evidence_ids:

        row = connection.execute(
            """
            SELECT *

            FROM classification_evidence

            WHERE evidence_id = ?
            """,
            (evidence_id,)
        ).fetchone()

        if row is None:

            raise ValueError(
                f"Evidence {evidence_id} does not exist."
            )

        if row["claim_id"] != claim_id:

            raise ValueError(
                "Evidence belongs to another "
                "classification claim."
            )

        evidence.append(dict(row))

    roles = {
        row["evidence_role"]
        for row in evidence
    }

    if new_status in ("candidate", "supported"):

        if "supporting" not in roles:

            raise ValueError(
                f"A {new_status} classification "
                "requires supporting evidence."
            )

    if new_status == "rejected":

        if "contradicting" not in roles:

            raise ValueError(
                "A rejected classification requires "
                "contradicting evidence."
            )

    if new_status == "disputed":

        if not {
            "supporting",
            "contradicting"
        }.issubset(roles):

            raise ValueError(
                "A disputed classification requires "
                "supporting and contradicting evidence."
            )

    return evidence


def validate_pending_review(
    connection,
    claim,
    evidence_ids,
    new_status
):
    """Require unresolved conflicting evidence to be considered."""

    conflict_roles = set()

    # Consider evidence opposing the proposed conclusion.

    if new_status in ("candidate", "supported"):

        conflict_roles.add("contradicting")

    elif new_status == "rejected":

        conflict_roles.add("supporting")

    elif new_status == "disputed":

        conflict_roles.update(
            ("supporting", "contradicting")
        )

    # Preserve outstanding review obligations associated
    # with the previous scientific conclusion.

    if claim["review_required"]:

        if claim["scientific_status"] in (
            "candidate",
            "supported"
        ):

            conflict_roles.add("contradicting")

        elif claim["scientific_status"] == "rejected":

            conflict_roles.add("supporting")

    if not conflict_roles:

        return

    placeholders = ", ".join(
        "?" for _ in conflict_roles
    )

    rows = connection.execute(
        f"""
        SELECT evidence.evidence_id

        FROM classification_evidence AS evidence

        WHERE evidence.claim_id = ?

          AND evidence.evidence_role IN ({placeholders})

          AND NOT EXISTS (

              SELECT 1

              FROM classification_assessment_evidence
                  AS reviewed

              JOIN classification_assessments
                  AS assessment

                ON assessment.assessment_id
                   = reviewed.assessment_id

               AND assessment.claim_id
                   = reviewed.claim_id

              WHERE reviewed.evidence_id
                    = evidence.evidence_id

                AND reviewed.claim_id
                    = evidence.claim_id

                AND assessment.is_finalized = 1

                AND assessment.new_status = ?

          )
        """,
        (
            claim["claim_id"],
            *sorted(conflict_roles),
            new_status
        )
    ).fetchall()

    pending_ids = {
        row["evidence_id"]
        for row in rows
    }

    missing_ids = pending_ids - set(evidence_ids)

    if missing_ids:

        raise ValueError(
            "Assessment must consider all pending "
            "conflicting evidence. Missing evidence IDs: "
            f"{sorted(missing_ids)}"
        )


# ============================================================
# SCIENTIFIC ASSESSMENT ENGINE
# ============================================================


def assess_classification(
    claim_id,
    new_status,
    assessment_reason,
    assessed_by,
    evidence_ids=None,
    database_path=None
):
    """Perform an explicit scientific classification assessment.

    Records the assessment and associated evidence,
    updates scientific status, and resolves review flags
    within a single database transaction.
    """

    validate_positive_id(claim_id, "Claim ID")

    new_status = validate_scientific_status(
        new_status
    )

    assessment_reason = validate_required_text(
        assessment_reason,
        "Assessment reason"
    )

    assessed_by = validate_required_text(
        assessed_by,
        "Assessed by"
    )

    evidence_ids = validate_assessment_evidence_ids(
        evidence_ids
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        claim = ensure_claim_exists(
            connection,
            claim_id
        )

        previous_status = claim["scientific_status"]

        validate_assessment_evidence(
            connection,
            claim_id,
            new_status,
            evidence_ids
        )

        validate_pending_review(
            connection,
            claim,
            evidence_ids,
            new_status
        )

        cursor = connection.execute(
            """
            INSERT INTO classification_assessments (

                claim_id,

                previous_status,

                new_status,

                assessment_reason,

                assessed_by,

                is_finalized

            )

            VALUES (?, ?, ?, ?, ?, 0)
            """,
            (
                claim_id,
                previous_status,
                new_status,
                assessment_reason,
                assessed_by
            )
        )

        assessment_id = cursor.lastrowid

        for evidence_id in evidence_ids:

            connection.execute(
                """
                INSERT INTO
                    classification_assessment_evidence (

                        assessment_id,

                        evidence_id,

                        claim_id
                    )

                VALUES (?, ?, ?)
                """,
                (
                    assessment_id,
                    evidence_id,
                    claim_id
                )
            )


        connection.execute(
            """
            UPDATE classification_assessments

            SET is_finalized = 1

            WHERE assessment_id = ?
            """,
            (assessment_id,)
        )

        connection.execute(
            """
            UPDATE classification_claims

            SET scientific_status = ?,

                review_required = 0

            WHERE claim_id = ?
            """,
            (
                new_status,
                claim_id
            )
        )

        synchronize_accepted_classifications(
            connection,
            claim["object_id"]
        )

        return assessment_id

# ============================================================
# ASSESSMENT HISTORY
# ============================================================


def get_classification_assessment_history(
    claim_id,
    database_path=None
):
    """Retrieve the complete scientific assessment history."""

    validate_positive_id(claim_id, "Claim ID")

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        ensure_claim_exists(
            connection,
            claim_id
        )

        rows = connection.execute(
            """
            SELECT *

            FROM classification_assessments

            WHERE claim_id = ?

            ORDER BY assessment_id
            """,
            (claim_id,)
        ).fetchall()

        history = []

        for row in rows:

            assessment = dict(row)

            evidence_rows = connection.execute(
                """
                SELECT evidence.*

                FROM classification_assessment_evidence
                    AS link

                JOIN classification_evidence AS evidence

                    ON evidence.evidence_id
                    = link.evidence_id

                WHERE link.assessment_id = ?

                ORDER BY evidence.evidence_id
                """,
                (assessment["assessment_id"],)
            ).fetchall()

            assessment["evidence"] = [
                dict(evidence_row)
                for evidence_row in evidence_rows
            ]

            assessment["evidence_ids"] = [
                evidence_row["evidence_id"]
                for evidence_row in evidence_rows
            ]

            history.append(assessment)

        return history
# ============================================================
# EXPLICIT PRIMARY CLASSIFICATION SELECTION
# ============================================================


def select_primary_classification(
    object_id,
    classification_id,
    selection_reason,
    selected_by,
    database_path=None
):
    """Persist an explicit scientific primary classification."""

    validate_positive_id(object_id, "Object ID")

    validate_classification_id(classification_id)

    selection_reason = validate_required_text(
        selection_reason,
        "Selection reason"
    )

    selected_by = validate_required_text(
        selected_by,
        "Selected by"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        ensure_object_exists(
            connection,
            object_id
        )

        ensure_classification_exists(
            connection,
            classification_id
        )

        # Validate eligibility before storing the preference.

        determine_primary_classification(
            connection,
            object_id,
            preferred_classification_id=classification_id
        )

        connection.execute(
            """
            INSERT INTO primary_classification_preferences (

                object_id,

                classification_id,

                selection_reason,

                selected_by
            )

            VALUES (?, ?, ?, ?)

            ON CONFLICT(object_id)

            DO UPDATE SET

                classification_id =
                    excluded.classification_id,

                selection_reason =
                    excluded.selection_reason,

                selected_by =
                    excluded.selected_by,

                selected_at =
                    CURRENT_TIMESTAMP
            """,
            (
                object_id,
                classification_id,
                selection_reason,
                selected_by
            )
        )

        return synchronize_accepted_classifications(
            connection,
            object_id
        )


def clear_primary_classification_preference(
    object_id,
    database_path=None
):
    """Remove an explicit preference and restore automatic selection."""

    validate_positive_id(object_id, "Object ID")

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        ensure_object_exists(
            connection,
            object_id
        )

        connection.execute(
            """
            DELETE FROM primary_classification_preferences

            WHERE object_id = ?
            """,
            (object_id,)
        )

        return synchronize_accepted_classifications(
            connection,
            object_id
        )


def get_primary_classification_preference(
    object_id,
    database_path=None
):
    """Retrieve the current explicit scientific preference."""

    validate_positive_id(object_id, "Object ID")

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        ensure_object_exists(
            connection,
            object_id
        )

        row = connection.execute(
            """
            SELECT
                preference.*,
                classification.classification_name

            FROM primary_classification_preferences
                AS preference

            JOIN classifications AS classification

                ON classification.classification_id
                = preference.classification_id

            WHERE preference.object_id = ?
            """,
            (object_id,)
        ).fetchone()

        if row is None:

            return None

        return dict(row)
