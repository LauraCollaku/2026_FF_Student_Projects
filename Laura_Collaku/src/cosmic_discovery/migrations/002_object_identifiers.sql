
-- Migration 002: Astronomical object identifiers and aliases

CREATE TABLE IF NOT EXISTS object_identifiers (

    identifier_id INTEGER PRIMARY KEY,

    object_id INTEGER NOT NULL,

    identifier_value TEXT NOT NULL,

    identifier_type TEXT NOT NULL
        CHECK (
            identifier_type IN ('alias', 'catalogue_id')
        ),

    catalogue_name TEXT,

    source_url TEXT,

    added_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (object_id)
        REFERENCES astronomical_objects(object_id)
        ON DELETE CASCADE,

    CHECK (
        (identifier_type = 'alias' AND catalogue_name IS NULL)
        OR
        (
            identifier_type = 'catalogue_id'
            AND catalogue_name IS NOT NULL
            AND TRIM(catalogue_name) <> ''
        )
    ),

    CHECK (TRIM(identifier_value) <> '')
);

-- Prevent duplicate aliases for the same object.
CREATE UNIQUE INDEX IF NOT EXISTS
idx_unique_object_alias
ON object_identifiers(object_id, LOWER(identifier_value))
WHERE identifier_type = 'alias';

-- A catalogue identifier must be unique within its catalogue.
CREATE UNIQUE INDEX IF NOT EXISTS
idx_unique_catalogue_identifier
ON object_identifiers(catalogue_name, identifier_value)
WHERE identifier_type = 'catalogue_id';

-- Improve object identifier lookup performance.
CREATE INDEX IF NOT EXISTS
idx_object_identifiers_object
ON object_identifiers(object_id);

-- Record successful migration.
INSERT INTO schema_migrations (version, description)
VALUES (
    '002',
    'Astronomical object identifiers and aliases'
);
