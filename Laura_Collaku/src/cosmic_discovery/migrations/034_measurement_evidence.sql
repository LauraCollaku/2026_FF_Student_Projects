-- Migration 034: Citation-based measurement evidence.

CREATE TABLE measurement_citation_evidence (

    evidence_id INTEGER PRIMARY KEY,

    measurement_id INTEGER NOT NULL,

    citation_id INTEGER NOT NULL,

    evidence_role TEXT NOT NULL
        CHECK (evidence_role IN (
            'supporting',
            'contradicting',
            'contextual'
        )),

    evidence_explanation TEXT NOT NULL
        CHECK (length(trim(evidence_explanation)) > 0),

    recorded_by TEXT NOT NULL
        CHECK (length(trim(recorded_by)) > 0),

    recorded_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (
        measurement_id,
        citation_id,
        evidence_role
    ),

    FOREIGN KEY (measurement_id)
        REFERENCES physical_measurements(measurement_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (citation_id)
        REFERENCES scientific_citations(citation_id)
        ON DELETE RESTRICT

);

CREATE INDEX idx_measurement_citation_evidence
ON measurement_citation_evidence(measurement_id);

CREATE TABLE measurement_evidence_assessments (

    assessment_id INTEGER PRIMARY KEY,

    evidence_id INTEGER NOT NULL,

    previous_status TEXT NOT NULL
        CHECK (previous_status IN (
            'unverified',
            'verified',
            'disputed',
            'rejected'
        )),

    new_status TEXT NOT NULL
        CHECK (new_status IN (
            'unverified',
            'verified',
            'disputed',
            'rejected'
        )),

    assessment_reason TEXT NOT NULL
        CHECK (length(trim(assessment_reason)) > 0),

    assessed_by TEXT NOT NULL
        CHECK (length(trim(assessed_by)) > 0),

    recorded_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CHECK (previous_status <> new_status),

    FOREIGN KEY (evidence_id)
        REFERENCES measurement_citation_evidence(evidence_id)
        ON DELETE RESTRICT

);

CREATE INDEX idx_measurement_evidence_assessments
ON measurement_evidence_assessments (
    evidence_id,
    assessment_id
);

CREATE VIEW measurement_evidence_current_status AS

SELECT

    e.evidence_id,

    COALESCE(
        a.new_status,
        'unverified'
    ) AS current_status,

    a.assessment_id,

    a.assessment_reason,

    a.assessed_by,

    a.recorded_at AS assessed_at

FROM measurement_citation_evidence AS e

LEFT JOIN measurement_evidence_assessments AS a

ON a.assessment_id = (

    SELECT MAX(h.assessment_id)

    FROM measurement_evidence_assessments AS h

    WHERE h.evidence_id = e.evidence_id

);

CREATE TRIGGER validate_measurement_evidence_transition

BEFORE INSERT ON measurement_evidence_assessments

BEGIN

    SELECT CASE

        WHEN NEW.previous_status IS NOT (

            SELECT current_status

            FROM measurement_evidence_current_status

            WHERE evidence_id = NEW.evidence_id

        )

        THEN RAISE(
            ABORT,
            'Invalid evidence assessment transition'
        )

    END;

    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM measurement_evidence_assessments

            WHERE assessment_id = NEW.assessment_id

        )

        THEN RAISE(
            ABORT,
            'Evidence assessments cannot be replaced'
        )

    END;

    SELECT CASE

        WHEN NEW.new_status = 'verified'

        AND NOT EXISTS (

            SELECT 1

            FROM measurement_citation_evidence AS e

            JOIN scientific_citations AS c
                ON c.citation_id = e.citation_id

            JOIN publication_current_status AS p
                ON p.publication_id = c.publication_id

            WHERE e.evidence_id = NEW.evidence_id

              AND p.current_status = 'source_inspected'

        )

        THEN RAISE(
            ABORT,
            'Publication must be inspected before evidence verification'
        )

    END;

END;

CREATE TRIGGER validate_measurement_evidence_assessment_order
AFTER INSERT ON measurement_evidence_assessments
WHEN NEW.assessment_id <= 0
OR EXISTS (
    SELECT 1
    FROM measurement_evidence_assessments
    WHERE assessment_id > NEW.assessment_id
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Invalid evidence assessment order'
    );
END;

CREATE TRIGGER protect_measurement_evidence_update
BEFORE UPDATE ON measurement_citation_evidence
BEGIN
    SELECT RAISE(
        ABORT,
        'Measurement evidence is immutable'
    );
END;

CREATE TRIGGER protect_measurement_evidence_delete
BEFORE DELETE ON measurement_citation_evidence
BEGIN
    SELECT RAISE(
        ABORT,
        'Measurement evidence cannot be deleted'
    );
END;

CREATE TRIGGER protect_measurement_evidence_replacement
BEFORE INSERT ON measurement_citation_evidence
WHEN EXISTS (
    SELECT 1
    FROM measurement_citation_evidence
    WHERE evidence_id = NEW.evidence_id
       OR (
           measurement_id = NEW.measurement_id
           AND citation_id = NEW.citation_id
           AND evidence_role = NEW.evidence_role
       )
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Measurement evidence cannot be replaced'
    );
END;

CREATE TRIGGER protect_measurement_evidence_assessment_update
BEFORE UPDATE ON measurement_evidence_assessments
BEGIN
    SELECT RAISE(
        ABORT,
        'Evidence assessment history is immutable'
    );
END;

CREATE TRIGGER protect_measurement_evidence_assessment_delete
BEFORE DELETE ON measurement_evidence_assessments
BEGIN
    SELECT RAISE(
        ABORT,
        'Evidence assessment history is immutable'
    );
END;

CREATE VIEW measurement_scientific_evidence AS

SELECT

    e.*,

    c.publication_id,

    c.locator_type,

    c.locator_value,

    c.evidence_summary,

    s.current_status AS assessment_status,

    s.assessment_reason,

    p.current_status AS publication_status,

    CASE

        WHEN s.current_status = 'verified'
         AND p.current_status = 'source_inspected'

        THEN 1

        ELSE 0

    END AS currently_verified,

    CASE

        WHEN s.current_status IN (
            'disputed',
            'rejected'
        )

        OR p.current_status IN (
            'disputed',
            'retracted'
        )

        THEN 1

        ELSE 0

    END AS requires_scientific_warning

FROM measurement_citation_evidence AS e

JOIN scientific_citations AS c
    ON c.citation_id = e.citation_id

JOIN measurement_evidence_current_status AS s
    ON s.evidence_id = e.evidence_id

JOIN publication_current_status AS p
    ON p.publication_id = c.publication_id;

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '034',
    'Measurement evidence and scientific assessments'
);
