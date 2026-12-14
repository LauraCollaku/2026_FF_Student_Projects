-- Migration 035: Scientific measurement context.

CREATE TABLE measurement_contexts (

    context_id INTEGER PRIMARY KEY,

    measurement_id INTEGER NOT NULL UNIQUE,

    quantity_definition TEXT NOT NULL
        CHECK (length(trim(quantity_definition)) > 0),

    measurement_method TEXT,

    reference_frame TEXT,

    reference_epoch TEXT,

    spatial_region TEXT,

    wavelength_band TEXT,

    physical_model TEXT,

    model_assumptions TEXT,

    uncertainty_definition TEXT,

    confidence_level REAL
        CHECK (
            confidence_level IS NULL
            OR (
                typeof(confidence_level) IN (
                    'real',
                    'integer'
                )
                AND confidence_level > 0
                AND confidence_level <= 1
            )
        ),

    applicability_notes TEXT,

    recorded_by TEXT NOT NULL
        CHECK (length(trim(recorded_by)) > 0),

    recorded_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (measurement_id)
        REFERENCES physical_measurements(measurement_id)
        ON DELETE RESTRICT

);

CREATE TRIGGER protect_measurement_context_update
BEFORE UPDATE ON measurement_contexts
BEGIN
    SELECT RAISE(
        ABORT,
        'Measurement context is immutable'
    );
END;

CREATE TRIGGER protect_measurement_context_delete
BEFORE DELETE ON measurement_contexts
BEGIN
    SELECT RAISE(
        ABORT,
        'Measurement context cannot be deleted'
    );
END;

CREATE TRIGGER protect_measurement_context_replacement
BEFORE INSERT ON measurement_contexts
WHEN EXISTS (
    SELECT 1
    FROM measurement_contexts
    WHERE context_id = NEW.context_id
       OR measurement_id = NEW.measurement_id
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Measurement context cannot be replaced'
    );
END;

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '035',
    'Scientific measurement context'
);
