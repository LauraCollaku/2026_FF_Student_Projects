-- Migration 016: Scientific assessment history protection.


-- ============================================================
-- ASSESSMENT FINALIZATION
-- ============================================================

-- Existing assessments are treated as completed assessments.

ALTER TABLE classification_assessments

ADD COLUMN is_finalized INTEGER NOT NULL DEFAULT 1

CHECK (is_finalized IN (0, 1));


-- ============================================================
-- PROTECT COMPLETED ASSESSMENTS
-- ============================================================

CREATE TRIGGER protect_finalized_assessment_update

BEFORE UPDATE ON classification_assessments

WHEN OLD.is_finalized = 1

BEGIN

    SELECT RAISE(
        ABORT,
        'Finalized scientific assessments cannot be modified.'
    );

END;


CREATE TRIGGER protect_finalized_assessment_delete

BEFORE DELETE ON classification_assessments

WHEN OLD.is_finalized = 1

BEGIN

    SELECT RAISE(
        ABORT,
        'Finalized scientific assessments cannot be deleted.'
    );

END;


-- ============================================================
-- PROTECT HISTORICAL EVIDENCE ASSOCIATIONS
-- ============================================================

CREATE TRIGGER protect_assessment_evidence_insert

BEFORE INSERT ON classification_assessment_evidence

WHEN EXISTS (

    SELECT 1

    FROM classification_assessments

    WHERE assessment_id = NEW.assessment_id

      AND is_finalized = 1

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Cannot add evidence to a finalized assessment.'
    );

END;


CREATE TRIGGER protect_assessment_evidence_update

BEFORE UPDATE ON classification_assessment_evidence

WHEN EXISTS (

    SELECT 1

    FROM classification_assessments

    WHERE assessment_id IN (
        OLD.assessment_id,
        NEW.assessment_id
    )

      AND is_finalized = 1

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Finalized assessment evidence links cannot be modified.'
    );

END;


CREATE TRIGGER protect_assessment_evidence_delete

BEFORE DELETE ON classification_assessment_evidence

WHEN EXISTS (

    SELECT 1

    FROM classification_assessments

    WHERE assessment_id = OLD.assessment_id

      AND is_finalized = 1

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Finalized assessment evidence links cannot be deleted.'
    );

END;


-- ============================================================
-- PROTECT PREVIOUSLY ASSESSED EVIDENCE
-- ============================================================

CREATE TRIGGER protect_assessed_evidence_update

BEFORE UPDATE ON classification_evidence

WHEN EXISTS (

    SELECT 1

    FROM classification_assessment_evidence AS link

    JOIN classification_assessments AS assessment

      ON assessment.assessment_id = link.assessment_id

    WHERE link.evidence_id = OLD.evidence_id

      AND assessment.is_finalized = 1

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Previously assessed scientific evidence cannot be modified.'
    );

END;


CREATE TRIGGER protect_assessed_evidence_delete

BEFORE DELETE ON classification_evidence

WHEN EXISTS (

    SELECT 1

    FROM classification_assessment_evidence AS link

    JOIN classification_assessments AS assessment

      ON assessment.assessment_id = link.assessment_id

    WHERE link.evidence_id = OLD.evidence_id

      AND assessment.is_finalized = 1

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Previously assessed scientific evidence cannot be deleted.'
    );

END;


-- ============================================================
-- PROTECT ASSESSED CLAIMS
-- ============================================================

CREATE TRIGGER protect_assessed_claim_identity

BEFORE UPDATE OF claim_id, object_id, classification_id

ON classification_claims

WHEN EXISTS (

    SELECT 1

    FROM classification_assessments

    WHERE claim_id = OLD.claim_id

      AND is_finalized = 1

)

BEGIN

    SELECT RAISE(
        ABORT,
        'An assessed scientific claim cannot change its identity.'
    );

END;


CREATE TRIGGER protect_assessed_claim_delete

BEFORE DELETE ON classification_claims

WHEN EXISTS (

    SELECT 1

    FROM classification_assessments

    WHERE claim_id = OLD.claim_id

      AND is_finalized = 1

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Assessed scientific claims cannot be deleted.'
    );

END;


-- ============================================================
-- PROTECT ASTRONOMICAL ENTITIES WITH SCIENTIFIC HISTORY
-- ============================================================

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


-- ============================================================
-- REGISTER MIGRATION
-- ============================================================

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '016',
    'Scientific assessment history protection'
);
