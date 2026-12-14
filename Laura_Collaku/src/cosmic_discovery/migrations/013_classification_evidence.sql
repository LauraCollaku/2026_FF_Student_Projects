-- Scientific classification claims, evidence and assessments.

CREATE TABLE classification_claims (

    claim_id INTEGER PRIMARY KEY,

    object_id INTEGER NOT NULL,

    classification_id INTEGER NOT NULL,

    scientific_status TEXT NOT NULL
        DEFAULT 'unverified'
        CHECK (
            scientific_status IN (
                'unverified',
                'candidate',
                'supported',
                'disputed',
                'rejected'
            )
        ),

    review_required INTEGER NOT NULL
        DEFAULT 0
        CHECK (review_required IN (0, 1)),

    notes TEXT,

    created_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (object_id)
        REFERENCES astronomical_objects(object_id)
        ON DELETE CASCADE,

    FOREIGN KEY (classification_id)
        REFERENCES classifications(classification_id)
        ON DELETE RESTRICT,

    UNIQUE (object_id, classification_id)

);


-- Scientific evidence associated with classification claims.

CREATE TABLE classification_evidence (

    evidence_id INTEGER PRIMARY KEY,

    claim_id INTEGER NOT NULL,

    source_name TEXT NOT NULL
        CHECK (length(trim(source_name)) > 0),

    source_url TEXT,

    bibcode TEXT,

    evidence_description TEXT NOT NULL
        CHECK (length(trim(evidence_description)) > 0),

    evidence_role TEXT NOT NULL
        CHECK (
            evidence_role IN (
                'supporting',
                'contradicting',
                'neutral'
            )
        ),

    retrieved_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (claim_id)
        REFERENCES classification_claims(claim_id)
        ON DELETE CASCADE,

    UNIQUE (claim_id, evidence_id)

);


-- Prevent identical evidence from being stored repeatedly.

CREATE UNIQUE INDEX
    idx_classification_evidence_unique

ON classification_evidence (

    claim_id,

    source_name,

    COALESCE(source_url, ''),

    COALESCE(bibcode, ''),

    evidence_description,

    evidence_role

);


-- Historical scientific classification assessments.

CREATE TABLE classification_assessments (

    assessment_id INTEGER PRIMARY KEY,

    claim_id INTEGER NOT NULL,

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
            length(trim(assessment_reason)) > 0
        ),

    assessed_by TEXT NOT NULL
        CHECK (
            length(trim(assessed_by)) > 0
        ),

    assessed_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (claim_id)
        REFERENCES classification_claims(claim_id)
        ON DELETE CASCADE,

    UNIQUE (claim_id, assessment_id)

);


-- Evidence explicitly considered during an assessment.

CREATE TABLE classification_assessment_evidence (

    assessment_id INTEGER NOT NULL,

    evidence_id INTEGER NOT NULL,

    claim_id INTEGER NOT NULL,

    PRIMARY KEY (assessment_id, evidence_id),

    FOREIGN KEY (claim_id, assessment_id)
        REFERENCES classification_assessments(
            claim_id,
            assessment_id
        )
        ON DELETE CASCADE,

    FOREIGN KEY (claim_id, evidence_id)
        REFERENCES classification_evidence(
            claim_id,
            evidence_id
        )
        ON DELETE RESTRICT

);


-- Automatically flag contradictory evidence without
-- changing the existing scientific classification.

CREATE TRIGGER flag_classification_conflict

AFTER INSERT ON classification_evidence

WHEN NEW.evidence_role = 'contradicting'

BEGIN

    UPDATE classification_claims

    SET review_required = 1

    WHERE claim_id = NEW.claim_id

      AND scientific_status IN (
          'supported',
          'candidate'
      );

END;


-- Supporting evidence can also challenge a rejection.

CREATE TRIGGER flag_classification_reconsideration

AFTER INSERT ON classification_evidence

WHEN NEW.evidence_role = 'supporting'

BEGIN

    UPDATE classification_claims

    SET review_required = 1

    WHERE claim_id = NEW.claim_id

      AND scientific_status = 'rejected';

END;


-- Indexes for efficient scientific queries.

CREATE INDEX idx_classification_claims_object

ON classification_claims(object_id);


CREATE INDEX idx_classification_claims_classification

ON classification_claims(classification_id);


CREATE INDEX idx_classification_claims_status

ON classification_claims(scientific_status);


CREATE INDEX idx_classification_claims_review

ON classification_claims(review_required)

WHERE review_required = 1;


CREATE INDEX idx_classification_evidence_claim

ON classification_evidence(claim_id);


CREATE INDEX idx_classification_assessments_claim

ON classification_assessments(claim_id);


CREATE INDEX idx_classification_assessment_evidence_id

ON classification_assessment_evidence(evidence_id);


-- Register migration.

INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '013',
    'Scientific classification evidence and assessments'
);
