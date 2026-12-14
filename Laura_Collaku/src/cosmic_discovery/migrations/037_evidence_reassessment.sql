-- Migration 037: Publication-dependent evidence reassessment.

CREATE TRIGGER invalidate_publication_evidence_verification

AFTER INSERT ON publication_verification_history

WHEN NEW.previous_status = 'source_inspected'

AND NEW.new_status <> 'source_inspected'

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

        'Automatic reassessment required following '
        || 'publication status change to '
        || NEW.new_status
        || '. Publication verification event: '
        || NEW.verification_id
        || '. Reason: '
        || NEW.verification_reason,

        NEW.verified_by

    FROM measurement_citation_evidence AS e

    JOIN scientific_citations AS c

        ON c.citation_id = e.citation_id

    JOIN measurement_evidence_current_status AS s

        ON s.evidence_id = e.evidence_id

    WHERE c.publication_id = NEW.publication_id

      AND s.current_status = 'verified';

END;

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '037',
    'Publication-dependent evidence reassessment'
);
