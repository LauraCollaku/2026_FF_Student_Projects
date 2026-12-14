
"""Scientific relationships between astronomical entities."""

import re
import sqlite3

from .database import get_connection


DEFAULT_RELATIONSHIP_TYPES = (

    (
        "has_component",
        "An entity contains another entity as a physical component.",
        "component_of",
        False
    ),

    (
        "orbits",
        "An entity follows an orbit around another entity.",
        "orbited_by",
        False
    ),

    (
        "has_satellite",
        "An entity possesses a natural satellite.",
        "satellite_of",
        False
    ),

    (
        "member_of",
        "An entity belongs to a larger astronomical system or group.",
        "has_member",
        False
    ),

    (
        "located_in",
        "An entity is spatially located within another entity or region.",
        "contains",
        False
    ),

    (
        "remnant_of",
        "An entity is the physical remnant of another entity or event.",
        "produced_remnant",
        False
    ),

    (
        "hosts",
        "An astronomical entity hosts another astronomical entity.",
        "hosted_by",
        False
    ),

    (
        "interacts_with",
        "Two entities undergo a physical interaction.",
        "interacts_with",
        True
    ),

    (
        "gravitationally_bound_to",
        "Two entities are gravitationally bound to one another.",
        "gravitationally_bound_to",
        True
    ),

    (
        "formed_from",
        "An entity originated through the evolution of another entity.",
        "gave_rise_to",
        False
    ),

    (
        "accretes_from",
        "An entity accretes matter supplied by another entity.",
        "supplies_matter_to",
        False
    ),

    (
        "merging_with",
        "Two entities are undergoing a physical merger.",
        "merging_with",
        True
    )
)


def validate_relationship_name(name):
    """Validate a machine-readable relationship name."""

    if not isinstance(name, str):

        raise ValueError(
            "Relationship name must be a string."
        )

    name = name.strip()

    if not re.fullmatch(
        r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*",
        name
    ):

        raise ValueError(
            "Relationship name must use lowercase snake_case."
        )

    return name


def validate_relationship_type(
    name,
    description,
    inverse_name,
    is_symmetric
):
    """Validate the scientific relationship definition."""

    name = validate_relationship_name(name)

    inverse_name = validate_relationship_name(
        inverse_name
    )

    if (
        not isinstance(description, str)
        or not description.strip()
    ):

        raise ValueError(
            "Relationship description cannot be empty."
        )

    if not isinstance(is_symmetric, bool):

        raise ValueError(
            "Symmetry status must be a boolean."
        )

    if is_symmetric and name != inverse_name:

        raise ValueError(
            "Symmetric relationships must be their own inverse."
        )

    if not is_symmetric and name == inverse_name:

        raise ValueError(
            "Asymmetric relationships require a distinct inverse."
        )

    return (
        name,
        description.strip(),
        inverse_name,
        is_symmetric
    )


def add_relationship_type(
    name,
    description,
    inverse_name,
    is_symmetric=False,
    database_path=None
):
    """Register a scientific relationship type."""

    name, description, inverse_name, is_symmetric = (
        validate_relationship_type(
            name,
            description,
            inverse_name,
            is_symmetric
        )
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        existing = connection.execute(
            """
            SELECT relationship_type_id
            FROM relationship_types
            WHERE name IN (?, ?)
               OR inverse_name IN (?, ?)
            """,
            (
                name,
                inverse_name,
                name,
                inverse_name
            )
        ).fetchone()

        if existing is not None:

            raise ValueError(
                "Relationship name or inverse already registered."
            )

        try:

            cursor = connection.execute(
                """
                INSERT INTO relationship_types (
                    name,
                    description,
                    inverse_name,
                    is_symmetric
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    name,
                    description,
                    inverse_name,
                    int(is_symmetric)
                )
            )

        except sqlite3.IntegrityError as error:

            raise ValueError(
                "Invalid relationship type."
            ) from error

        return cursor.lastrowid


def get_relationship_type(name, database_path=None):
    """Retrieve a relationship by its name or inverse name."""

    name = validate_relationship_name(name)

    with get_connection(database_path) as connection:

        row = connection.execute(
            """
            SELECT *
            FROM relationship_types
            WHERE name = ?
               OR inverse_name = ?
            """,
            (name, name)
        ).fetchone()

    if row is None:

        return None

    result = dict(row)

    result["is_symmetric"] = bool(
        result["is_symmetric"]
    )

    result["is_inverse"] = (
        name != result["name"]
    )

    return result


def get_all_relationship_types(database_path=None):
    """Retrieve all registered scientific relationship types."""

    with get_connection(database_path) as connection:

        rows = connection.execute(
            """
            SELECT *
            FROM relationship_types
            ORDER BY name
            """
        ).fetchall()

    results = []

    for row in rows:

        result = dict(row)

        result["is_symmetric"] = bool(
            result["is_symmetric"]
        )

        results.append(result)

    return results

def initialize_relationship_types(database_path=None):
    """Atomically initialize the default relationship vocabulary."""

    created_count = 0

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        for definition in DEFAULT_RELATIONSHIP_TYPES:

            name, description, inverse_name, is_symmetric = (
                validate_relationship_type(*definition)
            )

            existing = connection.execute(
                """
                SELECT *
                FROM relationship_types
                WHERE name IN (?, ?)
                   OR inverse_name IN (?, ?)
                """,
                (
                    name,
                    inverse_name,
                    name,
                    inverse_name
                )
            ).fetchall()

            if existing:

                if len(existing) != 1:

                    raise ValueError(
                        f"Conflicting relationship definitions: {name}"
                    )

                row = existing[0]

                if (
                    row["name"] != name
                    or row["inverse_name"] != inverse_name
                    or row["description"] != description
                    or row["is_symmetric"] != int(is_symmetric)
                ):

                    raise ValueError(
                        f"Incompatible relationship definition: {name}"
                    )

                continue

            connection.execute(
                """
                INSERT INTO relationship_types (
                    name,
                    description,
                    inverse_name,
                    is_symmetric
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    name,
                    description,
                    inverse_name,
                    int(is_symmetric)
                )
            )

            created_count += 1

    return created_count

SCIENTIFIC_STATUSES = frozenset({
    "unverified",
    "candidate",
    "supported",
    "disputed",
    "rejected"
})


def validate_object_id(object_id):
    """Validate an internal astronomical object identifier."""

    if (
        isinstance(object_id, bool)
        or not isinstance(object_id, int)
        or object_id <= 0
    ):
        raise ValueError(
            "Object ID must be a positive integer."
        )

    return object_id


def validate_scientific_status(status):
    """Validate the scientific status of a relationship."""

    if (
        not isinstance(status, str)
        or status not in SCIENTIFIC_STATUSES
    ):
        raise ValueError(
            "Invalid scientific relationship status."
        )

    return status


def resolve_relationship(
    connection,
    subject_object_id,
    relationship_name,
    target_object_id
):
    """Resolve a relationship into its canonical representation."""

    subject_object_id = validate_object_id(
        subject_object_id
    )

    target_object_id = validate_object_id(
        target_object_id
    )

    relationship_name = validate_relationship_name(
        relationship_name
    )

    if subject_object_id == target_object_id:

        raise ValueError(
            "An entity cannot have a relationship with itself."
        )

    rows = connection.execute(
        """
        SELECT *
        FROM relationship_types
        WHERE name = ?
           OR inverse_name = ?
        """,
        (
            relationship_name,
            relationship_name
        )
    ).fetchall()

    if not rows:

        raise ValueError(
            f"Unknown relationship type: {relationship_name}"
        )

    if len(rows) != 1:

        raise ValueError(
            f"Ambiguous relationship type: {relationship_name}"
        )

    relationship = rows[0]

    if relationship_name != relationship["name"]:

        subject_object_id, target_object_id = (
            target_object_id,
            subject_object_id
        )

    if relationship["is_symmetric"]:

        subject_object_id, target_object_id = sorted(
            (
                subject_object_id,
                target_object_id
            )
        )

    return (
        subject_object_id,
        relationship["relationship_type_id"],
        target_object_id
    )


def add_object_relationship(
    subject_object_id,
    relationship_name,
    target_object_id,
    notes=None,
    database_path=None
):
    """Create or retrieve a canonical astronomical relationship."""

    if notes is not None:

        if not isinstance(notes, str):

            raise ValueError(
                "Relationship notes must be a string."
            )

        notes = notes.strip() or None

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        subject_id, type_id, target_id = (
            resolve_relationship(
                connection,
                subject_object_id,
                relationship_name,
                target_object_id
            )
        )

        for object_id in (subject_id, target_id):

            exists = connection.execute(
                """
                SELECT object_id
                FROM astronomical_objects
                WHERE object_id = ?
                """,
                (object_id,)
            ).fetchone()

            if exists is None:

                raise ValueError(
                    f"Astronomical object {object_id} does not exist."
                )

        existing = connection.execute(
            """
            SELECT relationship_id
            FROM object_relationships
            WHERE subject_object_id = ?
              AND relationship_type_id = ?
              AND target_object_id = ?
            """,
            (
                subject_id,
                type_id,
                target_id
            )
        ).fetchone()

        if existing is not None:

            return existing["relationship_id"]

        cursor = connection.execute(
            """
            INSERT INTO object_relationships (
                subject_object_id,
                relationship_type_id,
                target_object_id,
                scientific_status,
                notes
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                subject_id,
                type_id,
                target_id,
                "unverified",
                notes
            )
        )

        return cursor.lastrowid

def get_object_relationships(
    object_id,
    database_path=None
):
    """Retrieve relationships from an entity's perspective."""

    object_id = validate_object_id(object_id)

    with get_connection(database_path) as connection:

        exists = connection.execute(
            """
            SELECT object_id
            FROM astronomical_objects
            WHERE object_id = ?
            """,
            (object_id,)
        ).fetchone()

        if exists is None:

            raise ValueError(
                f"Astronomical object {object_id} does not exist."
            )

        rows = connection.execute(
            """
            SELECT
                r.relationship_id,
                r.subject_object_id,
                r.target_object_id,
                r.scientific_status,
                r.notes,
                r.created_at,
                t.name,
                t.inverse_name,
                t.is_symmetric,
                subject.canonical_name AS subject_name,
                target.canonical_name AS target_name

            FROM object_relationships AS r

            JOIN relationship_types AS t
                ON r.relationship_type_id =
                   t.relationship_type_id

            JOIN astronomical_objects AS subject
                ON r.subject_object_id =
                   subject.object_id

            JOIN astronomical_objects AS target
                ON r.target_object_id =
                   target.object_id

            WHERE r.subject_object_id = ?
               OR r.target_object_id = ?

            ORDER BY r.relationship_id
            """,
            (object_id, object_id)
        ).fetchall()

    results = []

    for row in rows:

        if row["subject_object_id"] == object_id:

            relationship_name = row["name"]

            connected_object_id = row["target_object_id"]

            connected_object_name = row["target_name"]

        else:

            relationship_name = row["inverse_name"]

            connected_object_id = row["subject_object_id"]

            connected_object_name = row["subject_name"]

        results.append({
            "relationship_id": row["relationship_id"],
            "object_id": object_id,
            "relationship_name": relationship_name,
            "connected_object_id": connected_object_id,
            "connected_object_name": connected_object_name,
            "is_symmetric": bool(row["is_symmetric"]),
            "scientific_status": row["scientific_status"],
            "notes": row["notes"],
            "created_at": row["created_at"]
        })

    return results

EVIDENCE_ROLES = frozenset({
    "supporting",
    "contradicting",
    "neutral"
})


def validate_evidence_role(evidence_role):
    """Validate the scientific role of an evidence record."""

    if (
        not isinstance(evidence_role, str)
        or evidence_role not in EVIDENCE_ROLES
    ):
        raise ValueError(
            "Invalid scientific evidence role."
        )

    return evidence_role


def validate_required_text(value, field_name):
    """Validate a required textual field."""

    if not isinstance(value, str) or not value.strip():

        raise ValueError(
            f"{field_name} must be a non-empty string."
        )

    return value.strip()


def validate_optional_text(value, field_name):
    """Normalize an optional textual field."""

    if value is None:

        return None

    if not isinstance(value, str):

        raise ValueError(
            f"{field_name} must be a string."
        )

    return value.strip() or None


def validate_relationship_id(relationship_id):
    """Validate an internal relationship identifier."""

    if (
        isinstance(relationship_id, bool)
        or not isinstance(relationship_id, int)
        or relationship_id <= 0
    ):

        raise ValueError(
            "Relationship ID must be a positive integer."
        )

    return relationship_id


def ensure_relationship_exists(connection, relationship_id):
    """Ensure that a scientific relationship exists."""

    row = connection.execute(
        """
        SELECT relationship_id
        FROM object_relationships
        WHERE relationship_id = ?
        """,
        (relationship_id,)
    ).fetchone()

    if row is None:

        raise ValueError(
            f"Relationship {relationship_id} does not exist."
        )


def add_relationship_evidence(
    relationship_id,
    source_name,
    evidence_description,
    evidence_role="neutral",
    source_url=None,
    bibcode=None,
    database_path=None
):
    """Register scientific evidence for a relationship."""

    relationship_id = validate_relationship_id(
        relationship_id
    )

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
        "Bibliographic code"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        ensure_relationship_exists(
            connection,
            relationship_id
        )

        existing = connection.execute(
            """
            SELECT evidence_id
            FROM relationship_evidence

            WHERE relationship_id = ?
              AND source_name = ?
              AND evidence_description = ?
              AND evidence_role = ?
              AND source_url IS ?
              AND bibcode IS ?
            """,
            (
                relationship_id,
                source_name,
                evidence_description,
                evidence_role,
                source_url,
                bibcode
            )
        ).fetchone()

        if existing is not None:

            return existing["evidence_id"]

        cursor = connection.execute(
            """
            INSERT INTO relationship_evidence (
                relationship_id,
                source_name,
                source_url,
                bibcode,
                evidence_description,
                evidence_role
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                relationship_id,
                source_name,
                source_url,
                bibcode,
                evidence_description,
                evidence_role
            )
        )

        return cursor.lastrowid


def get_relationship_evidence(
    relationship_id,
    evidence_role=None,
    database_path=None
):
    """Retrieve scientific evidence for a relationship."""

    relationship_id = validate_relationship_id(
        relationship_id
    )

    if evidence_role is not None:

        evidence_role = validate_evidence_role(
            evidence_role
        )

    with get_connection(database_path) as connection:

        ensure_relationship_exists(
            connection,
            relationship_id
        )

        rows = connection.execute(
            """
            SELECT *
            FROM relationship_evidence

            WHERE relationship_id = ?
              AND (? IS NULL OR evidence_role = ?)

            ORDER BY evidence_id
            """,
            (
                relationship_id,
                evidence_role,
                evidence_role
            )
        ).fetchall()

    return [dict(row) for row in rows]

def get_relationship_evidence_summary(
    relationship_id,
    database_path=None
):
    """Summarize the available scientific evidence."""

    relationship_id = validate_relationship_id(
        relationship_id
    )

    with get_connection(database_path) as connection:

        ensure_relationship_exists(
            connection,
            relationship_id
        )

        rows = connection.execute(
            """
            SELECT
                evidence_role,
                COUNT(*) AS evidence_count

            FROM relationship_evidence

            WHERE relationship_id = ?

            GROUP BY evidence_role
            """,
            (relationship_id,)
        ).fetchall()

    summary = {
        "relationship_id": relationship_id,
        "supporting": 0,
        "contradicting": 0,
        "neutral": 0,
        "total": 0
    }

    for row in rows:

        summary[row["evidence_role"]] = (
            row["evidence_count"]
        )

        summary["total"] += row["evidence_count"]

    return summary

def validate_evidence_ids(evidence_ids):
    """Validate and deduplicate assessment evidence identifiers."""

    if evidence_ids is None:
        return []

    if not isinstance(evidence_ids, (list, tuple)):
        raise ValueError(
            "Evidence IDs must be a list or tuple."
        )

    validated = []

    for evidence_id in evidence_ids:

        if (
            isinstance(evidence_id, bool)
            or not isinstance(evidence_id, int)
            or evidence_id <= 0
        ):
            raise ValueError(
                "Evidence ID must be a positive integer."
            )

        if evidence_id not in validated:
            validated.append(evidence_id)

    return validated


def validate_assessment_evidence(
    connection,
    relationship_id,
    new_status,
    evidence_ids
):
    """Validate evidence ownership and minimum status requirements."""

    evidence_roles = set()

    for evidence_id in evidence_ids:

        row = connection.execute(
            """
            SELECT relationship_id, evidence_role
            FROM relationship_evidence
            WHERE evidence_id = ?
            """,
            (evidence_id,)
        ).fetchone()

        if row is None:
            raise ValueError(
                f"Evidence {evidence_id} does not exist."
            )

        if row["relationship_id"] != relationship_id:
            raise ValueError(
                "Evidence belongs to a different relationship."
            )

        evidence_roles.add(row["evidence_role"])

    if (
        new_status == "supported"
        and "supporting" not in evidence_roles
    ):
        raise ValueError(
            "Supported status requires supporting evidence."
        )

    if (
        new_status == "rejected"
        and "contradicting" not in evidence_roles
    ):
        raise ValueError(
            "Rejected status requires contradicting evidence."
        )

    if new_status == "disputed":

        required_roles = {
            "supporting",
            "contradicting"
        }

        if not required_roles.issubset(evidence_roles):

            raise ValueError(
                "Disputed status requires supporting "
                "and contradicting evidence."
            )


def assess_relationship(
    relationship_id,
    new_status,
    assessment_reason,
    assessed_by,
    evidence_ids=None,
    database_path=None
):
    """Atomically assess a scientific relationship."""

    relationship_id = validate_relationship_id(
        relationship_id
    )

    new_status = validate_scientific_status(
        new_status
    )

    assessment_reason = validate_required_text(
        assessment_reason,
        "Assessment reason"
    )

    assessed_by = validate_required_text(
        assessed_by,
        "Assessor"
    )

    evidence_ids = validate_evidence_ids(
        evidence_ids
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        relationship = connection.execute(
            """
            SELECT scientific_status
            FROM object_relationships
            WHERE relationship_id = ?
            """,
            (relationship_id,)
        ).fetchone()

        if relationship is None:
            raise ValueError(
                f"Relationship {relationship_id} does not exist."
            )

        previous_status = relationship["scientific_status"]

        if previous_status == new_status:
            raise ValueError(
                "The relationship already has this status."
            )

        validate_assessment_evidence(
            connection,
            relationship_id,
            new_status,
            evidence_ids
        )

        cursor = connection.execute(
            """
            INSERT INTO relationship_assessments (
                relationship_id,
                previous_status,
                new_status,
                assessment_reason,
                assessed_by
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                relationship_id,
                previous_status,
                new_status,
                assessment_reason,
                assessed_by
            )
        )

        assessment_id = cursor.lastrowid

        connection.executemany(
            """
            INSERT INTO relationship_assessment_evidence (
                assessment_id,
                evidence_id
            )
            VALUES (?, ?)
            """,
            [
                (assessment_id, evidence_id)
                for evidence_id in evidence_ids
            ]
        )

        connection.execute(
            """
            UPDATE object_relationships
            SET scientific_status = ?
            WHERE relationship_id = ?
            """,
            (
                new_status,
                relationship_id
            )
        )

        return assessment_id

def get_relationship_assessment_history(
    relationship_id,
    database_path=None
):
    """Retrieve scientific assessments and their linked evidence."""

    relationship_id = validate_relationship_id(
        relationship_id
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        ensure_relationship_exists(
            connection,
            relationship_id
        )

        assessments = connection.execute(
            """
            SELECT *
            FROM relationship_assessments
            WHERE relationship_id = ?
            ORDER BY assessment_id
            """,
            (relationship_id,)
        ).fetchall()

        results = []

        for assessment in assessments:

            result = dict(assessment)

            evidence = connection.execute(
                """
                SELECT e.*
                FROM relationship_evidence AS e

                JOIN relationship_assessment_evidence AS ae
                    ON e.evidence_id = ae.evidence_id

                WHERE ae.assessment_id = ?

                ORDER BY e.evidence_id
                """,
                (assessment["assessment_id"],)
            ).fetchall()

            result["evidence"] = [
                dict(row)
                for row in evidence
            ]

            results.append(result)

    return results
