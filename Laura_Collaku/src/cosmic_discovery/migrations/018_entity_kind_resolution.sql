-- Migration 018: Scientific entity-kind resolution.
--
-- Represent unresolved and ambiguous fundamental
-- entity kinds without asserting unsupported identities.

CREATE TABLE astronomical_objects_new (

    object_id INTEGER PRIMARY KEY,

    canonical_name TEXT NOT NULL UNIQUE,

    object_type TEXT NOT NULL,

    ra_deg REAL,

    dec_deg REAL,

    entity_kind TEXT

        CHECK (
            entity_kind IN (
                'object',
                'system',
                'structure',
                'event',
                'phenomenon'
            )
        ),

    entity_kind_status TEXT NOT NULL
        DEFAULT 'unresolved'

        CHECK (
            entity_kind_status IN (
                'resolved',
                'unresolved',
                'ambiguous'
            )
        ),

    CHECK (

        (
            entity_kind_status = 'resolved'
            AND entity_kind IS NOT NULL
        )

        OR

        (
            entity_kind_status IN (
                'unresolved',
                'ambiguous'
            )
            AND entity_kind IS NULL
        )

    )

);


-- Existing entity kinds are not necessarily
-- supported by scientific classification assessments.

INSERT INTO astronomical_objects_new (
    object_id,
    canonical_name,
    object_type,
    ra_deg,
    dec_deg,
    entity_kind,
    entity_kind_status
)

SELECT
    object_id,
    canonical_name,
    object_type,
    ra_deg,
    dec_deg,
    NULL,
    'unresolved'

FROM astronomical_objects;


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


INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '018',
    'Represent scientific entity-kind resolution and uncertainty'
);
