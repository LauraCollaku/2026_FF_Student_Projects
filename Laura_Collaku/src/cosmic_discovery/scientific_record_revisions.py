"""Auditable corrections to scientific citations and contexts."""

import json

from datetime import date

from .database import get_connection

from .measurements import (
    validate_positive_id,
    validate_text,
    validate_numeric,
)

from .publications import (
    normalize_publication_identifier,
)

from .scientific_citations import (
    CITATION_LOCATOR_TYPES,
)


CITATION_FIELDS = frozenset({
    "locator_type",
    "locator_value",
    "evidence_summary",
    "source_url",
    "source_version",
    "accessed_on",
})


CONTEXT_FIELDS = frozenset({
    "quantity_definition",
    "measurement_method",
    "reference_frame",
    "reference_epoch",
    "spatial_region",
    "wavelength_band",
    "physical_model",
    "model_assumptions",
    "uncertainty_definition",
    "confidence_level",
    "applicability_notes",
})


CONFIGURATIONS = {

    "citation": (
        "scientific_citations",
        "scientific_citation_revisions",
        "citation_id",
        CITATION_FIELDS,
        frozenset({
            "locator_type",
            "locator_value",
            "evidence_summary",
        }),
    ),

    "context": (
        "measurement_contexts",
        "measurement_context_revisions",
        "context_id",
        CONTEXT_FIELDS,
        frozenset({
            "quantity_definition",
        }),
    ),

}


def _revise_record(
    record_type,
    record_id,
    corrections,
    revision_reason,
    revised_by,
    source_url,
    database_path,
):

    validate_positive_id(
        record_id,
        "record_id"
    )

    if not isinstance(corrections, dict):

        raise ValueError(
            "Corrections must be a dictionary"
        )

    if not corrections:

        raise ValueError(
            "Corrections cannot be empty"
        )

    (
        original_table,
        revision_table,
        identity,
        allowed_fields,
        required_fields,
    ) = CONFIGURATIONS[record_type]

    if set(corrections) - allowed_fields:

        raise ValueError(
            "Unsupported scientific correction field"
        )

    revision_reason = validate_text(
        revision_reason,
        "revision_reason",
        required=True
    )

    revised_by = validate_text(
        revised_by,
        "revised_by",
        required=True
    )

    _, source_url = normalize_publication_identifier(
        "url",
        source_url
    )

    normalized = {}

    for field, value in corrections.items():

        if field == "confidence_level":

            if value is not None:

                value = float(
                    validate_numeric(value, field)
                )

                if not 0 < value <= 1:

                    raise ValueError(
                        "Invalid confidence level"
                    )

        else:

            value = validate_text(
                value,
                field,
                required=field in required_fields
            )

        if field == "locator_type":

            if value not in CITATION_LOCATOR_TYPES:

                raise ValueError(
                    "Invalid citation locator type"
                )

        if field == "source_url" and value is not None:

            _, value = normalize_publication_identifier(
                "url",
                value
            )

        if field == "accessed_on" and value is not None:

            value = date.fromisoformat(
                value
            ).isoformat()

        normalized[field] = value

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        original = connection.execute(
            f"""
            SELECT *
            FROM {original_table}
            WHERE {identity} = ?
            """,
            (record_id,)
        ).fetchone()

        if original is None:

            raise ValueError(
                "Unknown scientific record"
            )

        previous = connection.execute(
            f"""
            SELECT *
            FROM {revision_table}
            WHERE {identity} = ?
            ORDER BY revision_id DESC
            LIMIT 1
            """,
            (record_id,)
        ).fetchone()

        cumulative = {}

        previous_id = None

        if previous is not None:

            cumulative = json.loads(
                previous["corrected_content"]
            )

            previous_id = previous["revision_id"]

        effective = dict(original)

        effective.update(cumulative)

        if all(
            effective[field] == value
            for field, value in normalized.items()
        ):

            raise ValueError(
                "Correction does not change the record"
            )

        cumulative.update(normalized)

        effective.update(normalized)

        if record_type == "context":

            if effective["confidence_level"] is not None:

                validate_text(
                    effective["uncertainty_definition"],
                    "uncertainty_definition",
                    required=True
                )

        cursor = connection.execute(
            f"""
            INSERT INTO {revision_table} (
                {identity},
                previous_revision_id,
                corrected_content,
                revision_reason,
                revised_by,
                source_url
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                record_id,
                previous_id,
                json.dumps(
                    cumulative,
                    allow_nan=False,
                    sort_keys=True
                ),
                revision_reason,
                revised_by,
                source_url,
            )
        )

        return cursor.lastrowid


def revise_scientific_citation(
    citation_id,
    corrections,
    revision_reason,
    revised_by,
    source_url,
    *,
    database_path=None,
):

    return _revise_record(
        "citation",
        citation_id,
        corrections,
        revision_reason,
        revised_by,
        source_url,
        database_path,
    )


def revise_measurement_context(
    context_id,
    corrections,
    revision_reason,
    revised_by,
    source_url,
    *,
    database_path=None,
):

    return _revise_record(
        "context",
        context_id,
        corrections,
        revision_reason,
        revised_by,
        source_url,
        database_path,
    )


def _get_revision_history(
    record_type,
    record_id,
    database_path,
):

    validate_positive_id(
        record_id,
        "record_id"
    )

    (
        original_table,
        revision_table,
        identity,
        _,
        _,
    ) = CONFIGURATIONS[record_type]

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        exists = connection.execute(
            f"""
            SELECT 1
            FROM {original_table}
            WHERE {identity} = ?
            """,
            (record_id,)
        ).fetchone()

        if exists is None:

            raise ValueError(
                "Unknown scientific record"
            )

        history = []

        for row in connection.execute(
            f"""
            SELECT *
            FROM {revision_table}
            WHERE {identity} = ?
            ORDER BY revision_id
            """,
            (record_id,)
        ):

            revision = dict(row)

            revision["corrected_content"] = json.loads(
                revision["corrected_content"]
            )

            history.append(revision)

        return history


def get_citation_revision_history(
    citation_id,
    database_path=None,
):

    return _get_revision_history(
        "citation",
        citation_id,
        database_path
    )


def get_context_revision_history(
    context_id,
    database_path=None,
):

    return _get_revision_history(
        "context",
        context_id,
        database_path
    )
