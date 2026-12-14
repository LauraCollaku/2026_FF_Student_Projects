-- Migration 027: Scientific measurement integrity hardening.


-- Prevent replacement of existing immutable measurements.

CREATE TRIGGER prevent_physical_measurement_replacement

BEFORE INSERT ON physical_measurements

WHEN EXISTS (

    SELECT 1

    FROM physical_measurements

    WHERE measurement_id = NEW.measurement_id

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Existing scientific measurement cannot be replaced'
    );

END;


-- Prevent invalid measurement identifiers.

CREATE TRIGGER validate_physical_measurement_identifier

AFTER INSERT ON physical_measurements

WHEN NEW.measurement_id <= 0

BEGIN

    SELECT RAISE(
        ABORT,
        'Measurement identifier must be positive'
    );

END;


-- Enforce quantity-specific physical constraints.

CREATE TRIGGER validate_physical_measurement_value

BEFORE INSERT ON physical_measurements

BEGIN

    SELECT CASE

        WHEN NEW.measurement_value < 0

        AND EXISTS (

            SELECT 1

            FROM physical_quantities

            WHERE quantity_id = NEW.quantity_id

              AND quantity_name IN (

                  'mass',
                  'radius',
                  'diameter',
                  'distance',
                  'effective_temperature',
                  'luminosity',
                  'age',
                  'orbital_period',
                  'orbital_separation',
                  'orbital_eccentricity'

              )

        )

        THEN RAISE(
            ABORT,
            'Physical quantity cannot be negative'
        )

    END;


    SELECT CASE

        WHEN NEW.measurement_value <= -1

        AND EXISTS (

            SELECT 1

            FROM physical_quantities

            WHERE quantity_id = NEW.quantity_id

              AND quantity_name = 'redshift'

        )

        THEN RAISE(
            ABORT,
            'Redshift must be greater than -1'
        )

    END;

END;


-- Protect existing scientific quantity definitions,
-- including definitions not yet referenced by measurements.

CREATE TRIGGER protect_quantity_registry_update

BEFORE UPDATE ON physical_quantities

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific quantity definitions are immutable'
    );

END;


CREATE TRIGGER protect_quantity_registry_delete

BEFORE DELETE ON physical_quantities

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific quantity definitions cannot be deleted'
    );

END;


CREATE TRIGGER protect_unit_registry_update

BEFORE UPDATE ON measurement_units

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific unit definitions are immutable'
    );

END;


CREATE TRIGGER protect_unit_registry_delete

BEFORE DELETE ON measurement_units

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific unit definitions cannot be deleted'
    );

END;


-- Prevent registry replacement through INSERT OR REPLACE.
-- Exact duplicate definitions remain compatible with
-- the idempotent registry initializer.

CREATE TRIGGER prevent_quantity_registry_replacement

BEFORE INSERT ON physical_quantities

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

            NEW.quantity_id > 0

            AND q.quantity_id IS NOT NEW.quantity_id

        )

    )

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Conflicting scientific quantity definition'
    );

END;


CREATE TRIGGER prevent_unit_registry_replacement

BEFORE INSERT ON measurement_units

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

            NEW.unit_id > 0

            AND u.unit_id IS NOT NEW.unit_id

        )

    )

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Conflicting scientific unit definition'
    );

END;


-- Validate existing measurements before completing migration.

CREATE TABLE measurement_migration_027_guard (

    valid INTEGER NOT NULL CHECK (valid = 1)

);


INSERT INTO measurement_migration_027_guard (valid)

SELECT CASE

    WHEN EXISTS (

        SELECT 1

        FROM physical_measurements AS m

        JOIN physical_quantities AS q

            ON q.quantity_id = m.quantity_id

        WHERE m.measurement_id <= 0

           OR (

               m.measurement_value < 0

               AND q.quantity_name IN (

                   'mass',
                   'radius',
                   'diameter',
                   'distance',
                   'effective_temperature',
                   'luminosity',
                   'age',
                   'orbital_period',
                   'orbital_separation',
                   'orbital_eccentricity'

               )

           )

           OR (

               q.quantity_name = 'redshift'

               AND m.measurement_value <= -1

           )

    )

    THEN 0

    ELSE 1

END;


DROP TABLE measurement_migration_027_guard;


INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '027',
    'Scientific measurement integrity hardening'
);
