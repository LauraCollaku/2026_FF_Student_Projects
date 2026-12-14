-- Migration 022: Scientific measurement provenance protection
--
-- Preserve original scientific measurements and the
-- registered definitions required to interpret them.


-- Scientific measurements must not be modified.

CREATE TRIGGER protect_scientific_measurement_update

BEFORE UPDATE ON physical_measurements

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific measurement records are immutable'
    );

END;


-- Scientific measurements must not be deleted.

CREATE TRIGGER protect_scientific_measurement_delete

BEFORE DELETE ON physical_measurements

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific measurement records cannot be deleted'
    );

END;


-- Protect unit definitions referenced by measurements.

CREATE TRIGGER protect_referenced_measurement_unit_update

BEFORE UPDATE ON measurement_units

WHEN EXISTS (

    SELECT 1

    FROM physical_measurements

    WHERE unit_id = OLD.unit_id
)

BEGIN

    SELECT RAISE(
        ABORT,
        'Referenced measurement units cannot be modified'
    );

END;


CREATE TRIGGER protect_referenced_measurement_unit_delete

BEFORE DELETE ON measurement_units

WHEN EXISTS (

    SELECT 1

    FROM physical_measurements

    WHERE unit_id = OLD.unit_id
)

BEGIN

    SELECT RAISE(
        ABORT,
        'Referenced measurement units cannot be deleted'
    );

END;


-- Protect physical quantity definitions referenced
-- by scientific measurements.

CREATE TRIGGER protect_referenced_quantity_update

BEFORE UPDATE ON physical_quantities

WHEN EXISTS (

    SELECT 1

    FROM physical_measurements

    WHERE quantity_id = OLD.quantity_id
)

BEGIN

    SELECT RAISE(
        ABORT,
        'Referenced physical quantities cannot be modified'
    );

END;


CREATE TRIGGER protect_referenced_quantity_delete

BEFORE DELETE ON physical_quantities

WHEN EXISTS (

    SELECT 1

    FROM physical_measurements

    WHERE quantity_id = OLD.quantity_id
)

BEGIN

    SELECT RAISE(
        ABORT,
        'Referenced physical quantities cannot be deleted'
    );

END;


INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '022',
    'Protect scientific measurements and referenced definitions'
);
