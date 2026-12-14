
-- Migration 009
-- Scientific relationship assessment history.

CREATE TABLE IF NOT EXISTS relationship_assessments (

    assessment_id INTEGER PRIMARY KEY,

    relationship_id INTEGER NOT NULL,

    previous_status TEXT NOT NULL
        CHECK (
            previous_status IN (
                'unverified',
                'candidate',
                'supported',
                'disputed',
                'rejected'
            )
        ),

    new_status TEXT NOT NULL
        CHECK (
            new_status IN (
                'unverified',
                'candidate',
                'supported',
                'disputed',
                'rejected'
            )
        ),

    assessment_reason TEXT NOT NULL
        CHECK (
            LENGTH(TRIM(assessment_reason)) > 0
        ),

    assessed_by TEXT NOT NULL
        CHECK (
            LENGTH(TRIM(assessed_by)) > 0
        ),

    assessed_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CHECK (previous_status != new_status),

    FOREIGN KEY (relationship_id)
        REFERENCES object_relationships(relationship_id)
        ON DELETE CASCADE
);


CREATE INDEX IF NOT EXISTS idx_assessment_relationship
ON relationship_assessments(relationship_id);


CREATE INDEX IF NOT EXISTS idx_assessment_status
ON relationship_assessments(new_status);


CREATE TABLE IF NOT EXISTS relationship_assessment_evidence (

    assessment_id INTEGER NOT NULL,

    evidence_id INTEGER NOT NULL,

    PRIMARY KEY (assessment_id, evidence_id),

    FOREIGN KEY (assessment_id)
        REFERENCES relationship_assessments(assessment_id)
        ON DELETE CASCADE,

    FOREIGN KEY (evidence_id)
        REFERENCES relationship_evidence(evidence_id)
        ON DELETE CASCADE
);


CREATE INDEX IF NOT EXISTS idx_assessment_evidence_id
ON relationship_assessment_evidence(evidence_id);


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '009',
    'Create scientific relationship assessment history'
);
