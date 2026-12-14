-- Migration 024: Scientific measurement status history.


CREATE TABLE measurement_status_history (

    status_event_id INTEGER PRIMARY KEY,

    measurement_id INTEGER NOT NULL,

    previous_status TEXT NOT NULL,

    new_status TEXT NOT NULL,

    assessment_reason TEXT NOT NULL
        CHECK (length(trim(assessment_reason)) > 0),

    assessed_by TEXT NOT NULL
        CHECK (length(trim(assessed_by)) > 0),

    source_url TEXT,

    recorded_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CHECK (
        previous_status IN (
            'active',
            'disputed',
            'superseded',
            'invalidated',
            'retracted'
        )
    ),

    CHECK (
        new_status IN (
            'active',
            'disputed',
            'superseded',
            'invalidated',
            'retracted'
        )
    ),

    CHECK (previous_status <> new_status),

    FOREIGN KEY (measurement_id)

        REFERENCES physical_measurements(measurement_id)

        ON DELETE RESTRICT

);


CREATE INDEX idx_measurement_status_history

ON measurement_status_history (
    measurement_id,
    status_event_id
);


-- Derive the latest assessment for each measurement.

CREATE VIEW measurement_current_status AS

SELECT

    m.measurement_id,

    COALESCE(h.new_status, 'active') AS current_status,

    h.status_event_id,

    h.assessment_reason,

    h.assessed_by,

    h.source_url,

    h.recorded_at AS assessed_at

FROM physical_measurements AS m

LEFT JOIN measurement_status_history AS h

    ON h.status_event_id = (

        SELECT MAX(previous.status_event_id)

        FROM measurement_status_history AS previous

        WHERE previous.measurement_id = m.measurement_id

    );


-- Validate scientific status transitions.

CREATE TRIGGER validate_measurement_status_transition

BEFORE INSERT ON measurement_status_history

BEGIN

    SELECT CASE

        WHEN NOT EXISTS (

            SELECT 1

            FROM physical_measurements

            WHERE measurement_id = NEW.measurement_id

        )

        THEN RAISE(
            ABORT,
            'Unknown scientific measurement'
        )

    END;


    SELECT CASE

        WHEN NEW.previous_status IS NOT (

            SELECT current_status

            FROM measurement_current_status

            WHERE measurement_id = NEW.measurement_id

        )

        THEN RAISE(
            ABORT,
            'Measurement status transition contradicts current state'
        )

    END;


    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM measurement_status_history

            WHERE status_event_id = NEW.status_event_id

        )

        THEN RAISE(
            ABORT,
            'Existing measurement status history cannot be replaced'
        )

    END;

END;


-- Ensure new status events are appended.

CREATE TRIGGER validate_measurement_status_event_order

AFTER INSERT ON measurement_status_history

WHEN NEW.status_event_id <= 0

OR EXISTS (

    SELECT 1

    FROM measurement_status_history

    WHERE status_event_id > NEW.status_event_id

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Measurement status events must be appended'
    );

END;


-- Protect historical scientific assessments.

CREATE TRIGGER protect_measurement_status_history_update

BEFORE UPDATE ON measurement_status_history

BEGIN

    SELECT RAISE(
        ABORT,
        'Measurement status history is immutable'
    );

END;


CREATE TRIGGER protect_measurement_status_history_delete

BEFORE DELETE ON measurement_status_history

BEGIN

    SELECT RAISE(
        ABORT,
        'Measurement status history cannot be deleted'
    );

END;


-- Ineligible measurements cannot become preferred.

CREATE TRIGGER validate_preferred_measurement_status

BEFORE INSERT ON measurement_preference_history

WHEN NEW.new_measurement_id IS NOT NULL

BEGIN

    SELECT CASE

        WHEN NOT EXISTS (

            SELECT 1

            FROM measurement_current_status

            WHERE measurement_id = NEW.new_measurement_id

              AND current_status IN ('active', 'disputed')

        )

        THEN RAISE(
            ABORT,
            'Measurement status does not permit preference selection'
        )

    END;

END;


-- Automatically withdraw a preference when its measurement
-- becomes scientifically ineligible.

CREATE TRIGGER withdraw_ineligible_measurement_preference

AFTER INSERT ON measurement_status_history

WHEN NEW.new_status IN (
    'superseded',
    'invalidated',
    'retracted'
)

BEGIN

    INSERT INTO measurement_preference_history (

        object_id,

        quantity_id,

        previous_measurement_id,

        new_measurement_id,

        action,

        selection_reason,

        selected_by

    )

    SELECT

        p.object_id,

        p.quantity_id,

        p.measurement_id,

        NULL,

        'cleared',

        'Automatic withdrawal following status assessment: '
            || NEW.new_status
            || '. '
            || NEW.assessment_reason,

        NEW.assessed_by

    FROM preferred_measurements AS p

    WHERE p.measurement_id = NEW.measurement_id;

END;


INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '024',
    'Scientific measurement status history and eligibility'
);
