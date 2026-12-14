
-- Migration 008
-- Scientific relationships between astronomical entities.

CREATE TABLE IF NOT EXISTS relationship_types (

    relationship_type_id INTEGER PRIMARY KEY,

    name TEXT NOT NULL UNIQUE
        CHECK (LENGTH(TRIM(name)) > 0),

    description TEXT NOT NULL
        CHECK (LENGTH(TRIM(description)) > 0),

    inverse_name TEXT NOT NULL
        CHECK (LENGTH(TRIM(inverse_name)) > 0),

    is_symmetric INTEGER NOT NULL DEFAULT 0
        CHECK (is_symmetric IN (0, 1)),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);


CREATE TABLE IF NOT EXISTS object_relationships (

    relationship_id INTEGER PRIMARY KEY,

    subject_object_id INTEGER NOT NULL,

    relationship_type_id INTEGER NOT NULL,

    target_object_id INTEGER NOT NULL,

    scientific_status TEXT NOT NULL DEFAULT 'unverified'
        CHECK (
            scientific_status IN (
                'unverified',
                'candidate',
                'supported',
                'disputed',
                'rejected'
            )
        ),

    notes TEXT,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (subject_object_id != target_object_id),

    UNIQUE (
        subject_object_id,
        relationship_type_id,
        target_object_id
    ),

    FOREIGN KEY (subject_object_id)
        REFERENCES astronomical_objects(object_id)
        ON DELETE CASCADE,

    FOREIGN KEY (target_object_id)
        REFERENCES astronomical_objects(object_id)
        ON DELETE CASCADE,

    FOREIGN KEY (relationship_type_id)
        REFERENCES relationship_types(relationship_type_id)
        ON DELETE RESTRICT
);


CREATE TABLE IF NOT EXISTS relationship_evidence (

    evidence_id INTEGER PRIMARY KEY,

    relationship_id INTEGER NOT NULL,

    source_name TEXT NOT NULL
        CHECK (LENGTH(TRIM(source_name)) > 0),

    source_url TEXT,

    bibcode TEXT,

    evidence_description TEXT NOT NULL
        CHECK (LENGTH(TRIM(evidence_description)) > 0),

    evidence_role TEXT NOT NULL DEFAULT 'neutral'
        CHECK (
            evidence_role IN (
                'supporting',
                'contradicting',
                'neutral'
            )
        ),

    retrieved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (relationship_id)
        REFERENCES object_relationships(relationship_id)
        ON DELETE CASCADE
);


CREATE INDEX IF NOT EXISTS idx_relationship_subject
ON object_relationships(subject_object_id);


CREATE INDEX IF NOT EXISTS idx_relationship_target
ON object_relationships(target_object_id);


CREATE INDEX IF NOT EXISTS idx_relationship_type
ON object_relationships(relationship_type_id);


CREATE INDEX IF NOT EXISTS idx_relationship_evidence
ON relationship_evidence(relationship_id);


CREATE INDEX IF NOT EXISTS idx_relationship_bibcode
ON relationship_evidence(bibcode);


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '008',
    'Create scientific astronomical relationships and evidence'
);
