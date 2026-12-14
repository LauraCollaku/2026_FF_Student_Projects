"""Physical interpretation and context of measurements."""

from .database import get_connection

from .measurements import (
    validate_positive_id,
    validate_text,
    validate_numeric,
)


def add_measurement_context(
    measurement_id,
    quantity_definition,
    recorded_by,
    *,
    measurement_method=None,
    reference_frame=None,
    reference_epoch=None,
    spatial_region=None,
    wavelength_band=None,
    physical_model=None,
    model_assumptions=None,
    uncertainty_definition=None,
    confidence_level=None,
    applicability_notes=None,
    database_path=None,
):

    validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    quantity_definition = validate_text(
        quantity_definition,
        "quantity_definition",
        required=True
    )

    recorded_by = validate_text(
        recorded_by,
        "recorded_by",
        required=True
    )

    if confidence_level is not None:

        confidence_level = validate_numeric(
            confidence_level,
            "confidence_level"
        )

        if not 0 < confidence_level <= 1:

            raise ValueError(
                "Confidence level must be in (0, 1]"
            )

        uncertainty_definition = validate_text(
            uncertainty_definition,
            "uncertainty_definition",
            required=True
        )

    metadata = [

        validate_text(value, field)

        for field, value in [

            ("measurement_method", measurement_method),
            ("reference_frame", reference_frame),
            ("reference_epoch", reference_epoch),
            ("spatial_region", spatial_region),
            ("wavelength_band", wavelength_band),
            ("physical_model", physical_model),
            ("model_assumptions", model_assumptions),
            ("uncertainty_definition", uncertainty_definition),
            ("applicability_notes", applicability_notes),

        ]

    ]

    with get_connection(database_path) as connection:

        connection.execute("BEGIN IMMEDIATE")

        exists = connection.execute(
            """
            SELECT measurement_id
            FROM physical_measurements
            WHERE measurement_id = ?
            """,
            (measurement_id,)
        ).fetchone()

        if exists is None:

            raise ValueError("Unknown measurement")

        cursor = connection.execute(
            """
            INSERT INTO measurement_contexts (
                measurement_id,
                quantity_definition,
                measurement_method,
                reference_frame,
                reference_epoch,
                spatial_region,
                wavelength_band,
                physical_model,
                model_assumptions,
                uncertainty_definition,
                applicability_notes,
                confidence_level,
                recorded_by
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                measurement_id,
                quantity_definition,
                *metadata,
                confidence_level,
                recorded_by
            )
        )

        return cursor.lastrowid


def get_measurement_context(
    measurement_id,
    database_path=None,
):

    validate_positive_id(
        measurement_id,
        "measurement_id"
    )

    with get_connection(database_path) as connection:

        connection.execute("BEGIN")

        exists = connection.execute(
            """
            SELECT measurement_id
            FROM physical_measurements
            WHERE measurement_id = ?
            """,
            (measurement_id,)
        ).fetchone()

        if exists is None:

            raise ValueError("Unknown measurement")

        row = connection.execute(
            """
            SELECT *
            FROM measurement_contexts
            WHERE measurement_id = ?
            """,
            (measurement_id,)
        ).fetchone()

        return None if row is None else dict(row)
