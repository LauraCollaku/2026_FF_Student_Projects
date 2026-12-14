-- Migration 023: Event-sourced scientific preferences.
--
-- Scientific preference history becomes the authoritative
-- record from which current preferences are derived.


-- 1. Validate existing historical transitions before migration.

CREATE TABLE measurement_migration_023_guard (
    valid INTEGER NOT NULL CHECK (valid = 1)
);


INSERT INTO measurement_migration_023_guard (valid)

SELECT CASE WHEN EXISTS (

    SELECT 1

    FROM (

        SELECT
            previous_measurement_id,

            LAG(new_measurement_id) OVER (
                PARTITION BY object_id, quantity_id
                ORDER BY history_id
            ) AS expected_previous

        FROM measurement_preference_history

    ) AS transitions

    WHERE previous_measurement_id IS NOT expected_previous

)

THEN 0 ELSE 1 END;


-- 2. Derive the latest scientific preference event.

CREATE VIEW latest_measurement_preference_events AS

SELECT h.*

FROM measurement_preference_history AS h

WHERE h.history_id = (

    SELECT MAX(previous.history_id)

    FROM measurement_preference_history AS previous

    WHERE previous.object_id = h.object_id

      AND previous.quantity_id = h.quantity_id
);


-- 3. Verify that existing preferences match their history.

INSERT INTO measurement_migration_023_guard (valid)

SELECT CASE WHEN EXISTS (

    SELECT 1

    FROM preferred_measurements AS p

    LEFT JOIN latest_measurement_preference_events AS h

        ON h.object_id = p.object_id

        AND h.quantity_id = p.quantity_id

    WHERE h.new_measurement_id IS NOT p.measurement_id

       OR h.selection_reason IS NOT p.selection_reason

       OR h.selected_by IS NOT p.selected_by

)

THEN 0 ELSE 1 END;


INSERT INTO measurement_migration_023_guard (valid)

SELECT CASE WHEN EXISTS (

    SELECT 1

    FROM latest_measurement_preference_events AS h

    LEFT JOIN preferred_measurements AS p

        ON p.object_id = h.object_id

        AND p.quantity_id = h.quantity_id

    WHERE h.new_measurement_id IS NOT p.measurement_id

)

THEN 0 ELSE 1 END;


-- 4. Remove the independently writable preference table.

DROP TABLE preferred_measurements;


-- 5. Replace it with a derived read-only view.

CREATE VIEW preferred_measurements AS

SELECT

    object_id,

    quantity_id,

    new_measurement_id AS measurement_id,

    selection_reason,

    selected_by,

    recorded_at AS selected_at

FROM latest_measurement_preference_events

WHERE new_measurement_id IS NOT NULL;


-- 6. Validate every new scientific transition.

CREATE TRIGGER validate_measurement_preference_transition

BEFORE INSERT ON measurement_preference_history

BEGIN

    SELECT CASE

        WHEN NEW.previous_measurement_id IS NOT (

            SELECT measurement_id

            FROM preferred_measurements

            WHERE object_id = NEW.object_id

              AND quantity_id = NEW.quantity_id

        )

        THEN RAISE(
            ABORT,
            'Preference transition contradicts current scientific state'
        )

    END;


    -- Prevent replacement of existing history identifiers.

    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM measurement_preference_history

            WHERE history_id = NEW.history_id
        )

        THEN RAISE(
            ABORT,
            'Existing scientific history cannot be replaced'
        )

    END;

END;


-- 7. Prevent insertion into the middle of existing history.

CREATE TRIGGER validate_measurement_history_order

AFTER INSERT ON measurement_preference_history

WHEN EXISTS (

    SELECT 1

    FROM measurement_preference_history

    WHERE history_id > NEW.history_id
)

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific history events must be appended chronologically'
    );

END;


-- 8. Remove the migration validation table.

DROP TABLE measurement_migration_023_guard;


-- 9. Register the completed migration.

INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '023',
    'Event-sourced scientific measurement preferences'
);
