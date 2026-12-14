
-- Migration 003: Standardized astronomical catalogue registry

-- Main catalogue registry.
CREATE TABLE IF NOT EXISTS catalogues (
    catalogue_id INTEGER PRIMARY KEY,
    canonical_name TEXT NOT NULL UNIQUE COLLATE NOCASE,
    full_name TEXT,
    official_url TEXT,
    description TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Alternative names for catalogues.
CREATE TABLE IF NOT EXISTS catalogue_aliases (
    alias_id INTEGER PRIMARY KEY,
    catalogue_id INTEGER NOT NULL,
    alias TEXT NOT NULL,
    added_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (catalogue_id)
        REFERENCES catalogues(catalogue_id)
        ON DELETE CASCADE,

    CHECK (TRIM(alias) <> '')
);

-- Prevent duplicate catalogue aliases.
CREATE UNIQUE INDEX IF NOT EXISTS
idx_unique_catalogue_alias
ON catalogue_aliases(LOWER(TRIM(alias)));

-- Add a proper catalogue relationship to object identifiers.
ALTER TABLE object_identifiers
ADD COLUMN catalogue_id INTEGER
REFERENCES catalogues(catalogue_id)
ON DELETE RESTRICT;

-- Migrate existing catalogue names into the registry.
INSERT OR IGNORE INTO catalogues (canonical_name)
SELECT DISTINCT TRIM(catalogue_name)
FROM object_identifiers
WHERE identifier_type = 'catalogue_id'
AND catalogue_name IS NOT NULL
AND TRIM(catalogue_name) <> '';

-- Connect existing identifiers to their catalogue records.
UPDATE object_identifiers
SET catalogue_id = (
    SELECT catalogue_id
    FROM catalogues
    WHERE LOWER(canonical_name) = LOWER(
        object_identifiers.catalogue_name
    )
)
WHERE identifier_type = 'catalogue_id';

-- Enforce uniqueness using the standardized catalogue relationship.
CREATE UNIQUE INDEX IF NOT EXISTS
idx_unique_catalogue_identifier_normalized
ON object_identifiers(
    catalogue_id,
    LOWER(TRIM(identifier_value))
)
WHERE identifier_type = 'catalogue_id';

-- Improve catalogue lookup performance.
CREATE INDEX IF NOT EXISTS
idx_object_identifiers_catalogue
ON object_identifiers(catalogue_id);

-- Record migration.
INSERT INTO schema_migrations (version, description)
VALUES (
    '003',
    'Standardized astronomical catalogue registry'
);
