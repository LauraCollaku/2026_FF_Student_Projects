-- Migration 021: Scientific measurement preference history
--
-- Preserve the history of scientific measurement selections.


CREATE TABLE measurement_preference_history (

    history_id INTEGER PRIMARY KEY,

    object_id INTEGER NOT NULL,

    quantity_id INTEGER NOT NULL,

    previous_measurement_id INTEGER,

    new_measurement_id INTEGER,

    action TEXT NOT NULL

        CHECK (
            action IN (
                'selected',
                'replaced',
                'reaffirmed',
                'cleared'
            )
        ),

    selection_reason TEXT NOT NULL

        CHECK (
            length(trim(selection_reason)) > 0
        ),

    selected_by TEXT NOT NULL

        CHECK (
            length(trim(selected_by)) > 0
        ),

    recorded_at TEXT NOT NULL

        DEFAULT CURRENT_TIMESTAMP,

    CHECK (

        (
            action = 'selected'

            AND previous_measurement_id IS NULL

            AND new_measurement_id IS NOT NULL
        )

        OR

        (
            action = 'replaced'

            AND previous_measurement_id IS NOT NULL

            AND new_measurement_id IS NOT NULL

            AND previous_measurement_id
                != new_measurement_id
        )

        OR

        (
            action = 'reaffirmed'

            AND previous_measurement_id IS NOT NULL

            AND new_measurement_id IS NOT NULL

            AND previous_measurement_id
                = new_measurement_id
        )

        OR

        (
            action = 'cleared'

            AND previous_measurement_id IS NOT NULL

            AND new_measurement_id IS NULL
        )
    ),

    FOREIGN KEY (object_id)

        REFERENCES astronomical_objects(object_id)

        ON DELETE RESTRICT,

    FOREIGN KEY (quantity_id)

        REFERENCES physical_quantities(quantity_id)

        ON DELETE RESTRICT,

    FOREIGN KEY (
        previous_measurement_id,
        object_id,
        quantity_id
    )

        REFERENCES physical_measurements(
            measurement_id,
            object_id,
            quantity_id
        )

        ON DELETE RESTRICT,

    FOREIGN KEY (
        new_measurement_id,
        object_id,
        quantity_id
    )

        REFERENCES physical_measurements(
            measurement_id,
            object_id,
            quantity_id
        )

        ON DELETE RESTRICT
);


CREATE INDEX idx_measurement_preference_history

ON measurement_preference_history (
    object_id,
    quantity_id,
    history_id
);


-- Protect historical decisions against modification.

CREATE TRIGGER protect_measurement_history_update

BEFORE UPDATE ON measurement_preference_history

BEGIN

    SELECT RAISE(
        ABORT,
        'Measurement preference history is immutable'
    );

END;


-- Protect historical decisions against deletion.

CREATE TRIGGER protect_measurement_history_delete

BEFORE DELETE ON measurement_preference_history

BEGIN

    SELECT RAISE(
        ABORT,
        'Measurement preference history cannot be deleted'
    );

END;


-- Protect measurements referenced by scientific history.

CREATE TRIGGER protect_historical_measurement_update

BEFORE UPDATE ON physical_measurements

WHEN EXISTS (

    SELECT 1

    FROM measurement_preference_history

    WHERE previous_measurement_id = OLD.measurement_id

       OR new_measurement_id = OLD.measurement_id
)

BEGIN

    SELECT RAISE(
        ABORT,
        'Historically assessed measurements cannot be modified'
    );

END;


-- Preserve any preferences already present in migration 020.
-- This records the existing selection, not unknown earlier events.

INSERT INTO measurement_preference_history (
    object_id,
    quantity_id,
    previous_measurement_id,
    new_measurement_id,
    action,
    selection_reason,
    selected_by,
    recorded_at
)

SELECT
    object_id,
    quantity_id,
    NULL,
    measurement_id,
    'selected',
    selection_reason,
    selected_by,
    selected_at

FROM preferred_measurements;


INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '021',
    'Introduce immutable scientific measurement preference history'
);
