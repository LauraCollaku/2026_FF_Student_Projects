"""Scientific primary classification selection."""


PHYSICAL_DIMENSIONS = frozenset({
    "physical_nature",
    "physical_subtype",
    "morphology",
    "evolutionary_stage",
    "system_configuration"
})


def get_supported_classifications(connection, object_id):
    """Retrieve explicitly supported scientific classifications."""

    rows = connection.execute(
        """
        SELECT
            claim.claim_id,
            claim.classification_id,
            claim.review_required,
            classification.classification_name,
            classification.classification_dimension

        FROM classification_claims AS claim

        JOIN classifications AS classification

            ON classification.classification_id
            = claim.classification_id

        WHERE claim.object_id = ?

          AND claim.scientific_status = 'supported'

        ORDER BY
            classification.classification_name,
            classification.classification_id
        """,
        (object_id,)
    ).fetchall()

    return [
        dict(row)
        for row in rows
    ]


def get_ancestor_ids(connection, classification_id):
    """Retrieve all ancestors of a scientific classification."""

    rows = connection.execute(
        """
        WITH RECURSIVE ancestors(classification_id) AS (

            SELECT parent_classification_id

            FROM classification_hierarchy

            WHERE child_classification_id = ?

            UNION

            SELECT hierarchy.parent_classification_id

            FROM classification_hierarchy AS hierarchy

            JOIN ancestors

                ON hierarchy.child_classification_id
                = ancestors.classification_id
        )

        SELECT classification_id

        FROM ancestors
        """,
        (classification_id,)
    ).fetchall()

    return {
        row["classification_id"]
        for row in rows
    }


def get_primary_candidates(connection, object_id):
    """Determine the most specific eligible classifications."""

    supported = get_supported_classifications(
        connection,
        object_id
    )

    if not supported:
        return []

    ancestor_ids = set()

    for classification in supported:

        ancestor_ids.update(
            get_ancestor_ids(
                connection,
                classification["classification_id"]
            )
        )

    # Remove broader classifications when a supported
    # descendant provides a more specific description.

    candidates = [
        classification
        for classification in supported

        if classification["classification_id"]
        not in ancestor_ids
    ]

    # Prefer physical identity over observational labels
    # when the remaining candidates are unrelated.

    physical_candidates = [
        classification
        for classification in candidates

        if classification["classification_dimension"]
        in PHYSICAL_DIMENSIONS
    ]

    if physical_candidates:

        return physical_candidates

    return candidates


def determine_primary_classification(
    connection,
    object_id,
    preferred_classification_id=None
):
    """Determine a primary classification without arbitrary choices."""

    candidates = get_primary_candidates(
        connection,
        object_id
    )

    candidate_ids = {
        classification["classification_id"]
        for classification in candidates
    }

    if preferred_classification_id is not None:

        if preferred_classification_id not in candidate_ids:

            raise ValueError(
                "The preferred classification is not "
                "an eligible primary classification."
            )

        return {
            "classification_id":
                preferred_classification_id,

            "selection_method": "explicit",

            "selection_required": False,

            "candidates": candidates
        }

    if not candidates:

        return {
            "classification_id": None,
            "selection_method": "unclassified",
            "selection_required": False,
            "candidates": []
        }

    if len(candidates) == 1:

        return {
            "classification_id":
                candidates[0]["classification_id"],

            "selection_method": "automatic",

            "selection_required": False,

            "candidates": candidates
        }

    return {
        "classification_id": None,
        "selection_method": "ambiguous",
        "selection_required": True,
        "candidates": candidates
    }
# ============================================================
# ACCEPTED CLASSIFICATION SYNCHRONIZATION
# ============================================================


def synchronize_accepted_classifications(
    connection,
    object_id
):
    """Synchronize accepted assignments with supported claims.

    The caller must manage the surrounding transaction.
    """

    supported = get_supported_classifications(
        connection,
        object_id
    )

    supported_ids = {
        row["classification_id"]
        for row in supported
    }

    existing_rows = connection.execute(
        """
        SELECT classification_id

        FROM object_classifications

        WHERE object_id = ?
        """,
        (object_id,)
    ).fetchall()

    existing_ids = {
        row["classification_id"]
        for row in existing_rows
    }

    # Clear the previous primary assignment before
    # selecting a new one.

    connection.execute(
        """
        UPDATE object_classifications

        SET is_primary = 0

        WHERE object_id = ?

          AND is_primary = 1
        """,
        (object_id,)
    )

    # Remove classifications that are no longer supported.

    removed_ids = existing_ids - supported_ids

    for classification_id in sorted(removed_ids):

        connection.execute(
            """
            DELETE FROM object_classifications

            WHERE object_id = ?

              AND classification_id = ?
            """,
            (
                object_id,
                classification_id
            )
        )

    # Add newly supported classifications.

    inserted_ids = supported_ids - existing_ids

    for classification_id in sorted(inserted_ids):

        connection.execute(
            """
            INSERT INTO object_classifications (
                object_id,
                classification_id,
                is_primary
            )

            VALUES (?, ?, 0)
            """,
            (
                object_id,
                classification_id
            )
        )

    # Retrieve an explicitly selected preference.

    preference = connection.execute(
        """
        SELECT classification_id

        FROM primary_classification_preferences

        WHERE object_id = ?
        """,
        (object_id,)
    ).fetchone()

    preferred_id = None

    if preference is not None:

        candidates = get_primary_candidates(
            connection,
            object_id
        )

        candidate_ids = {
            row["classification_id"]
            for row in candidates
        }

        if preference["classification_id"] in candidate_ids:

            preferred_id = preference["classification_id"]

        else:

            # An unsupported or superseded preference
            # is no longer scientifically eligible.

            connection.execute(
                """
                DELETE FROM primary_classification_preferences

                WHERE object_id = ?
                """,
                (object_id,)
            )

    selection = determine_primary_classification(
        connection,
        object_id,
        preferred_classification_id=preferred_id
    )

    primary_id = selection["classification_id"]

    if primary_id is not None:

        connection.execute(
            """
            UPDATE object_classifications

            SET is_primary = 1

            WHERE object_id = ?

              AND classification_id = ?
            """,
            (
                object_id,
                primary_id
            )
        )

        primary_name = connection.execute(
            """
            SELECT classification_name

            FROM classifications

            WHERE classification_id = ?
            """,
            (primary_id,)
        ).fetchone()["classification_name"]

    elif selection["selection_required"]:

        primary_name = "Classification pending"

    else:

        primary_name = "Unclassified"

        # Synchronize the primary scientific classification.

    connection.execute(
        """
        UPDATE astronomical_objects

        SET object_type = ?

        WHERE object_id = ?
        """,
        (
            primary_name,
            object_id
        )
    )

    # Resolve the fundamental astronomical entity kind.

    from src.cosmic_discovery.entity_kind import (
        resolve_entity_kind
    )

    entity_resolution = resolve_entity_kind(
        connection,
        object_id
    )

    # Preserve compatibility with historical schemas.

    columns = {
        row["name"]

        for row in connection.execute(
            "PRAGMA table_info(astronomical_objects)"
        )
    }

    if "entity_kind_status" in columns:

        connection.execute(
            """
            UPDATE astronomical_objects

            SET
                entity_kind = ?,
                entity_kind_status = ?

            WHERE object_id = ?
            """,
            (
                entity_resolution["entity_kind"],
                entity_resolution["resolution_status"],
                object_id
            )
        )

    return {
        "object_id": object_id,

        "accepted_count": len(supported_ids),

        "inserted_count": len(inserted_ids),

        "removed_count": len(removed_ids),

        "primary_classification_id": primary_id,

        "object_type": primary_name,
	"entity_kind":
            entity_resolution["entity_kind"],

        "entity_kind_status":
            entity_resolution["resolution_status"],

        "entity_kind_candidates":
            entity_resolution["candidate_kinds"],
        "selection_method":
            selection["selection_method"],

        "selection_required":
            selection["selection_required"],

        "candidates":
            selection["candidates"]
    }
