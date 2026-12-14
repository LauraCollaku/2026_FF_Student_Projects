
-- Migration 001: Initial scientific database architecture

-- Track applied database migrations.
CREATE TABLE IF NOT EXISTS schema_migrations (
    version TEXT PRIMARY KEY,
    description TEXT NOT NULL,
    applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Distinguish different kinds of astronomical entities.
ALTER TABLE astronomical_objects
ADD COLUMN entity_kind TEXT NOT NULL DEFAULT 'object'
CHECK (
    entity_kind IN ('object', 'event', 'structure', 'phenomenon')
);

-- Controlled scientific classification catalogue.
CREATE TABLE IF NOT EXISTS classifications (
    classification_id INTEGER PRIMARY KEY,
    classification_name TEXT NOT NULL UNIQUE,
    classification_group TEXT NOT NULL,
    description TEXT
);

-- An entity can have multiple scientific classifications.
CREATE TABLE IF NOT EXISTS object_classifications (
    object_id INTEGER NOT NULL,
    classification_id INTEGER NOT NULL,
    is_primary INTEGER NOT NULL DEFAULT 0
        CHECK (is_primary IN (0, 1)),
    assigned_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (object_id, classification_id),

    FOREIGN KEY (object_id)
        REFERENCES astronomical_objects(object_id)
        ON DELETE CASCADE,

    FOREIGN KEY (classification_id)
        REFERENCES classifications(classification_id)
        ON DELETE RESTRICT
);

-- An entity cannot have two primary classifications.
CREATE UNIQUE INDEX IF NOT EXISTS
idx_one_primary_classification_per_object
ON object_classifications(object_id)
WHERE is_primary = 1;

-- Improve classification lookup performance.
CREATE INDEX IF NOT EXISTS
idx_object_classifications_classification
ON object_classifications(classification_id);

-- Record successful application of this migration.
INSERT INTO schema_migrations (version, description)
VALUES ('001', 'Initial scientific database architecture');
