-- Migration 026: Scientific correction relationship reassessment.

CREATE TABLE measurement_correction_status_history (

    status_event_id INTEGER PRIMARY KEY,

    correction_id INTEGER NOT NULL,

    previous_status TEXT NOT NULL,

    new_status TEXT NOT NULL,

    assessment_reason TEXT NOT NULL
        CHECK (length(trim(assessment_reason)) > 0),

    assessed_by TEXT NOT NULL
        CHECK (length(trim(assessed_by)) > 0),

    source_url TEXT,

    bibcode TEXT,

    doi TEXT,

    recorded_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CHECK (
        previous_status IN (
            'active',
            'disputed',
            'withdrawn',
            'rejected'
        )
    ),

    CHECK (
        new_status IN (
            'active',
            'disputed',
            'withdrawn',
            'rejected'
        )
    ),

    CHECK (previous_status <> new_status),

    FOREIGN KEY (correction_id)

        REFERENCES measurement_corrections(correction_id)

        ON DELETE RESTRICT

);


CREATE INDEX idx_correction_status_history

ON measurement_correction_status_history (
    correction_id,
    status_event_id
);


CREATE VIEW measurement_correction_current_status AS

SELECT

    c.correction_id,

    COALESCE(h.new_status, 'active') AS current_status,

    h.status_event_id,

    h.assessment_reason,

    h.assessed_by,

    h.source_url,

    h.bibcode,

    h.doi,

    h.recorded_at AS assessed_at

FROM measurement_corrections AS c

LEFT JOIN measurement_correction_status_history AS h

    ON h.status_event_id = (

        SELECT MAX(previous.status_event_id)

        FROM measurement_correction_status_history AS previous

        WHERE previous.correction_id = c.correction_id

    );


-- Current scientifically usable correction relationships.

CREATE VIEW current_measurement_corrections AS

SELECT

    c.*,

    s.current_status,

    s.assessment_reason,

    s.assessed_by,

    s.assessed_at,

    s.status_event_id,

    CASE

        WHEN s.current_status = 'disputed' THEN 1

        ELSE 0

    END AS requires_scientific_warning

FROM measurement_corrections AS c

JOIN measurement_correction_current_status AS s

    ON s.correction_id = c.correction_id

WHERE s.current_status IN (
    'active',
    'disputed'
);


-- Validate status transitions.

CREATE TRIGGER validate_correction_status_transition

BEFORE INSERT ON measurement_correction_status_history

BEGIN

    SELECT CASE

        WHEN NOT EXISTS (

            SELECT 1

            FROM measurement_corrections

            WHERE correction_id = NEW.correction_id

        )

        THEN RAISE(
            ABORT,
            'Unknown scientific correction'
        )

    END;


    SELECT CASE

        WHEN NEW.previous_status IS NOT (

            SELECT current_status

            FROM measurement_correction_current_status

            WHERE correction_id = NEW.correction_id

        )

        THEN RAISE(
            ABORT,
            'Correction status contradicts current state'
        )

    END;


    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM measurement_correction_status_history

            WHERE status_event_id = NEW.status_event_id

        )

        THEN RAISE(
            ABORT,
            'Existing correction status event cannot be replaced'
        )

    END;

END;


-- Enforce append-only assessment ordering.

CREATE TRIGGER validate_correction_status_event_order

AFTER INSERT ON measurement_correction_status_history

WHEN NEW.status_event_id <= 0

OR EXISTS (

    SELECT 1

    FROM measurement_correction_status_history

    WHERE status_event_id > NEW.status_event_id

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Correction status events must be appended'
    );

END;


-- Protect historical assessments.

CREATE TRIGGER protect_correction_status_history_update

BEFORE UPDATE ON measurement_correction_status_history

BEGIN

    SELECT RAISE(
        ABORT,
        'Correction status history is immutable'
    );

END;


CREATE TRIGGER protect_correction_status_history_delete

BEFORE DELETE ON measurement_correction_status_history

BEGIN

    SELECT RAISE(
        ABORT,
        'Correction status history cannot be deleted'
    );

END;


INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '026',
    'Scientific correction relationship reassessment'
);
