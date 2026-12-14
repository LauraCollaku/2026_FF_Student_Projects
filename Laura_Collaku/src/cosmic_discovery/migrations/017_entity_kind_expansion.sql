-- Migration 017: Expand astronomical entity kinds.
--
-- Requires the table reconstruction migration mechanism.
-- Existing entity identities and scientific records
-- must be preserved.

CREATE TABLE astronomical_objects_new (

    object_id INTEGER PRIMARY KEY,

    canonical_name TEXT NOT NULL UNIQUE,

    object_type TEXT NOT NULL,

    ra_deg REAL,

    dec_deg REAL,

    entity_kind TEXT NOT NULL DEFAULT 'object'

        CHECK (
            entity_kind IN (
                'object',
                'system',
                'structure',
                'event',
                'phenomenon'
            )
        )

);


-- Preserve all existing astronomical entities.

INSERT INTO astronomical_objects_new (
    object_id,
    canonical_name,
    object_type,
    ra_deg,
    dec_deg,
    entity_kind
)

SELECT
    object_id,
    canonical_name,
    object_type,
    ra_deg,
    dec_deg,
    entity_kind

FROM astronomical_objects;


-- Replace the original table.

DROP TABLE astronomical_objects;


ALTER TABLE astronomical_objects_new
RENAME TO astronomical_objects;


-- Restore scientific history protection.

CREATE TRIGGER protect_assessed_object_delete

BEFORE DELETE ON astronomical_objects

WHEN EXISTS (

    SELECT 1

    FROM classification_claims AS claim

    JOIN classification_assessments AS assessment

      ON assessment.claim_id = claim.claim_id

    WHERE claim.object_id = OLD.object_id

      AND assessment.is_finalized = 1

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Astronomical entities with classification history cannot be deleted.'
    );

END;


-- Record successful migration.

INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '017',
    'Expand astronomical entity kinds to include systems'
);
