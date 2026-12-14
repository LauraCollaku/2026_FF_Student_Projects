-- Migration 028: Scientific registry identity protection.

DROP TRIGGER prevent_quantity_registry_replacement;

DROP TRIGGER prevent_unit_registry_replacement;


CREATE TRIGGER prevent_quantity_registry_replacement

BEFORE INSERT ON physical_quantities

BEGIN

    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM physical_quantities AS q

            WHERE (

                q.quantity_id = NEW.quantity_id

                OR q.quantity_name = NEW.quantity_name

            )

            AND (

                q.quantity_name IS NOT NEW.quantity_name

                OR q.physical_dimension IS NOT NEW.physical_dimension

                OR q.description IS NOT NEW.description

                OR (

                    NEW.quantity_id != -1

                    AND q.quantity_id IS NOT NEW.quantity_id

                )

            )

        )

        THEN RAISE(
            ABORT,
            'Conflicting scientific quantity definition'
        )

    END;


    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM physical_quantities AS q

            WHERE q.quantity_name = NEW.quantity_name

              AND q.physical_dimension = NEW.physical_dimension

              AND q.description = NEW.description

              AND (

                  NEW.quantity_id = -1

                  OR q.quantity_id = NEW.quantity_id

              )

        )

        THEN RAISE(IGNORE)

    END;

END;


CREATE TRIGGER prevent_unit_registry_replacement

BEFORE INSERT ON measurement_units

BEGIN

    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM measurement_units AS u

            WHERE (

                u.unit_id = NEW.unit_id

                OR u.unit_symbol = NEW.unit_symbol

            )

            AND (

                u.unit_symbol IS NOT NEW.unit_symbol

                OR u.unit_name IS NOT NEW.unit_name

                OR u.physical_dimension IS NOT NEW.physical_dimension

                OR u.astropy_unit IS NOT NEW.astropy_unit

                OR (

                    NEW.unit_id != -1

                    AND u.unit_id IS NOT NEW.unit_id

                )

            )

        )

        THEN RAISE(
            ABORT,
            'Conflicting scientific unit definition'
        )

    END;


    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM measurement_units AS u

            WHERE u.unit_symbol = NEW.unit_symbol

              AND u.unit_name = NEW.unit_name

              AND u.physical_dimension = NEW.physical_dimension

              AND u.astropy_unit = NEW.astropy_unit

              AND (

                  NEW.unit_id = -1

                  OR u.unit_id = NEW.unit_id

              )

        )

        THEN RAISE(IGNORE)

    END;

END;


CREATE TRIGGER validate_quantity_registry_identifier

AFTER INSERT ON physical_quantities

WHEN NEW.quantity_id <= 0

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific quantity identifier must be positive'
    );

END;


CREATE TRIGGER validate_unit_registry_identifier

AFTER INSERT ON measurement_units

WHEN NEW.unit_id <= 0

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific unit identifier must be positive'
    );

END;


CREATE TABLE measurement_migration_028_guard (

    valid INTEGER NOT NULL CHECK (valid = 1)

);


INSERT INTO measurement_migration_028_guard (valid)

SELECT CASE

    WHEN EXISTS (

        SELECT 1

        FROM physical_quantities

        WHERE quantity_id <= 0

    )

    OR EXISTS (

        SELECT 1

        FROM measurement_units

        WHERE unit_id <= 0

    )

    THEN 0

    ELSE 1

END;


DROP TABLE measurement_migration_028_guard;


INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '028',
    'Scientific registry identity protection'
);
