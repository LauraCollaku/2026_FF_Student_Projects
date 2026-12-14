
-- Migration 005: SIMBAD astronomical classification dictionary.

CREATE TABLE IF NOT EXISTS simbad_object_types (
    otype TEXT PRIMARY KEY NOT NULL,
    label TEXT NOT NULL,
    description TEXT NOT NULL,
    comment TEXT,

    is_candidate INTEGER NOT NULL
        CHECK (is_candidate IN (0, 1)),

    otype_shortname TEXT,
    otype_longname TEXT,
    path TEXT,

    retrieved_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_simbad_types_candidate
ON simbad_object_types(is_candidate);

CREATE INDEX IF NOT EXISTS idx_simbad_types_path
ON simbad_object_types(path);

INSERT INTO schema_migrations (version, description)
VALUES (
    '005',
    'Create SIMBAD astronomical classification dictionary'
);

