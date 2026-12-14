-- Migration 025: Scientific measurement correction relationships.


CREATE TABLE measurement_corrections (

    correction_id INTEGER PRIMARY KEY,

    original_measurement_id INTEGER NOT NULL,

    replacement_measurement_id INTEGER NOT NULL,

    object_id INTEGER NOT NULL,

    quantity_id INTEGER NOT NULL,

    correction_type TEXT NOT NULL,

    correction_reason TEXT NOT NULL
        CHECK (length(trim(correction_reason)) > 0),

    recorded_by TEXT NOT NULL
        CHECK (length(trim(recorded_by)) > 0),

    source_url TEXT,

    bibcode TEXT,

    doi TEXT,

    recorded_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CHECK (
        original_measurement_id <>
        replacement_measurement_id
    ),

    CHECK (
        correction_type IN (
            'corrected_by',
            'superseded_by',
            'recalibrated_by',
            'reanalyzed_by'
        )
    ),

    UNIQUE (
        original_measurement_id,
        replacement_measurement_id,
        correction_type
    ),

    FOREIGN KEY (
        original_measurement_id,
        object_id,
        quantity_id
    )

    REFERENCES physical_measurements (
        measurement_id,
        object_id,
        quantity_id
    )

    ON DELETE RESTRICT,

    FOREIGN KEY (
        replacement_measurement_id,
        object_id,
        quantity_id
    )

    REFERENCES physical_measurements (
        measurement_id,
        object_id,
        quantity_id
    )

    ON DELETE RESTRICT

);


CREATE INDEX idx_measurement_corrections_original

ON measurement_corrections (
    original_measurement_id
);


CREATE INDEX idx_measurement_corrections_replacement

ON measurement_corrections (
    replacement_measurement_id
);


CREATE INDEX idx_measurement_corrections_entity_quantity

ON measurement_corrections (
    object_id,
    quantity_id
);


-- Prevent circular correction relationships.

CREATE TRIGGER prevent_measurement_correction_cycles

BEFORE INSERT ON measurement_corrections

BEGIN

    SELECT CASE

        WHEN EXISTS (

            WITH RECURSIVE reachable(measurement_id) AS (

                SELECT NEW.replacement_measurement_id

                UNION

                SELECT c.replacement_measurement_id

                FROM measurement_corrections AS c

                JOIN reachable AS r

                    ON c.original_measurement_id =
                       r.measurement_id

            )

            SELECT 1

            FROM reachable

            WHERE measurement_id =
                  NEW.original_measurement_id

        )

        THEN RAISE(
            ABORT,
            'Circular measurement correction relationship'
        )

    END;

END;


-- Prevent replacement of existing historical relationships.

CREATE TRIGGER prevent_measurement_correction_replacement

BEFORE INSERT ON measurement_corrections

BEGIN

    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM measurement_corrections

            WHERE correction_id = NEW.correction_id

               OR (

                    original_measurement_id =
                        NEW.original_measurement_id

                    AND replacement_measurement_id =
                        NEW.replacement_measurement_id

                    AND correction_type =
                        NEW.correction_type

               )

        )

        THEN RAISE(
            ABORT,
            'Existing measurement correction cannot be replaced'
        )

    END;

END;


-- Protect historical correction relationships.

CREATE TRIGGER protect_measurement_correction_update

BEFORE UPDATE ON measurement_corrections

BEGIN

    SELECT RAISE(
        ABORT,
        'Measurement correction history is immutable'
    );

END;


CREATE TRIGGER protect_measurement_correction_delete

BEFORE DELETE ON measurement_corrections

BEGIN

    SELECT RAISE(
        ABORT,
        'Measurement correction history cannot be deleted'
    );

END;


INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '025',
    'Scientific measurement correction relationships'
);
