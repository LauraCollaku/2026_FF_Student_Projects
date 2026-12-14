-- Migration 015: Scientific classification integrity.


-- ============================================================
-- PRE-MIGRATION VALIDATION
-- ============================================================

-- Refuse to migrate if historical assignments lack
-- corresponding supported scientific claims.

CREATE TEMP TABLE classification_integrity_preflight (

    validation_id INTEGER PRIMARY KEY

);


CREATE TEMP TRIGGER validate_existing_classifications

BEFORE INSERT ON classification_integrity_preflight

WHEN EXISTS (

    SELECT 1

    FROM object_classifications AS oc

    WHERE NOT EXISTS (

        SELECT 1

        FROM classification_claims AS cc

        WHERE cc.object_id = oc.object_id

          AND cc.classification_id = oc.classification_id

          AND cc.scientific_status = 'supported'

    )

)

BEGIN

    SELECT RAISE(

        ABORT,

        'Migration blocked: existing classifications lack supported claims.'

    );

END;


INSERT INTO classification_integrity_preflight (
    validation_id
)
VALUES (1);


DROP TRIGGER validate_existing_classifications;

DROP TABLE classification_integrity_preflight;


-- ============================================================
-- ACCEPTED CLASSIFICATION INSERT PROTECTION
-- ============================================================


CREATE TRIGGER require_supported_classification_insert

BEFORE INSERT ON object_classifications

WHEN NOT EXISTS (

    SELECT 1

    FROM classification_claims

    WHERE object_id = NEW.object_id

      AND classification_id = NEW.classification_id

      AND scientific_status = 'supported'

)

BEGIN

    SELECT RAISE(

        ABORT,

        'Accepted classification requires a supported scientific claim.'

    );

END;


-- ============================================================
-- ACCEPTED CLASSIFICATION UPDATE PROTECTION
-- ============================================================


CREATE TRIGGER require_supported_classification_update

BEFORE UPDATE OF object_id, classification_id

ON object_classifications

WHEN NOT EXISTS (

    SELECT 1

    FROM classification_claims

    WHERE object_id = NEW.object_id

      AND classification_id = NEW.classification_id

      AND scientific_status = 'supported'

)

BEGIN

    SELECT RAISE(

        ABORT,

        'Accepted classification requires a supported scientific claim.'

    );

END;


-- ============================================================
-- REGISTER MIGRATION
-- ============================================================


INSERT INTO schema_migrations (

    version,

    description

)

VALUES (

    '015',

    'Scientific classification integrity safeguards'

);
