

CREATE TRIGGER scientific_citation_revisions_validate_transition

BEFORE INSERT ON scientific_citation_revisions

BEGIN

    SELECT CASE

        WHEN NEW.previous_revision_id IS NOT (

            SELECT MAX(revision_id)

            FROM scientific_citation_revisions

            WHERE citation_id = NEW.citation_id

        )

        THEN RAISE(
            ABORT,
            'Invalid scientific revision transition'
        )

    END;

    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM scientific_citation_revisions

            WHERE revision_id = NEW.revision_id

        )

        THEN RAISE(
            ABORT,
            'Scientific revisions cannot be replaced'
        )

    END;

END;

CREATE TRIGGER scientific_citation_revisions_validate_order

AFTER INSERT ON scientific_citation_revisions

WHEN NEW.revision_id <= 0

OR EXISTS (

    SELECT 1

    FROM scientific_citation_revisions

    WHERE revision_id > NEW.revision_id

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Invalid scientific revision order'
    );

END;

CREATE TRIGGER scientific_citation_revisions_protect_update

BEFORE UPDATE ON scientific_citation_revisions

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific revision history is immutable'
    );

END;

CREATE TRIGGER scientific_citation_revisions_protect_delete

BEFORE DELETE ON scientific_citation_revisions

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific revision history is immutable'
    );

END;




CREATE TRIGGER measurement_context_revisions_validate_transition

BEFORE INSERT ON measurement_context_revisions

BEGIN

    SELECT CASE

        WHEN NEW.previous_revision_id IS NOT (

            SELECT MAX(revision_id)

            FROM measurement_context_revisions

            WHERE context_id = NEW.context_id

        )

        THEN RAISE(
            ABORT,
            'Invalid scientific revision transition'
        )

    END;

    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM measurement_context_revisions

            WHERE revision_id = NEW.revision_id

        )

        THEN RAISE(
            ABORT,
            'Scientific revisions cannot be replaced'
        )

    END;

END;

CREATE TRIGGER measurement_context_revisions_validate_order

AFTER INSERT ON measurement_context_revisions

WHEN NEW.revision_id <= 0

OR EXISTS (

    SELECT 1

    FROM measurement_context_revisions

    WHERE revision_id > NEW.revision_id

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Invalid scientific revision order'
    );

END;

CREATE TRIGGER measurement_context_revisions_protect_update

BEFORE UPDATE ON measurement_context_revisions

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific revision history is immutable'
    );

END;

CREATE TRIGGER measurement_context_revisions_protect_delete

BEFORE DELETE ON measurement_context_revisions

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific revision history is immutable'
    );

END;




CREATE TRIGGER reassess_corrected_citation

AFTER INSERT ON scientific_citation_revisions

BEGIN

    INSERT INTO measurement_evidence_assessments (
        evidence_id,
        previous_status,
        new_status,
        assessment_reason,
        assessed_by
    )

    SELECT

        e.evidence_id,

        'verified',

        'unverified',

        'Citation corrected; fresh evidence inspection required. '
        || NEW.revision_reason,

        NEW.revised_by

    FROM measurement_citation_evidence AS e

    JOIN measurement_evidence_current_status AS s

        ON s.evidence_id = e.evidence_id

    WHERE e.citation_id = NEW.citation_id

      AND s.current_status = 'verified';

END;

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '039',
    'Scientific revision integrity and reassessment'
);

