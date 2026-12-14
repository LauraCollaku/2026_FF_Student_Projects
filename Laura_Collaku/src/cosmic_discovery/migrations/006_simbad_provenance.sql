
CREATE TABLE IF NOT EXISTS simbad_objects (
    simbad_oid INTEGER PRIMARY KEY
        CHECK (simbad_oid > 0),

    object_id INTEGER NOT NULL UNIQUE,

    main_id TEXT NOT NULL
        CHECK (LENGTH(TRIM(main_id)) > 0),

    primary_type TEXT NOT NULL
        CHECK (LENGTH(TRIM(primary_type)) > 0),

    source_server TEXT NOT NULL,

    retrieved_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (object_id)
        REFERENCES astronomical_objects(object_id)
        ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS simbad_classification_provenance (
    provenance_id INTEGER PRIMARY KEY,

    simbad_oid INTEGER NOT NULL,

    reported_type TEXT NOT NULL
        CHECK (LENGTH(TRIM(reported_type)) > 0),

    bibcode TEXT,

    comments TEXT,

    retrieved_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (simbad_oid)
        REFERENCES simbad_objects(simbad_oid)
        ON DELETE CASCADE
);


CREATE UNIQUE INDEX IF NOT EXISTS
    idx_simbad_provenance_unique
ON simbad_classification_provenance (
    simbad_oid,
    reported_type,
    COALESCE(bibcode, ''),
    COALESCE(comments, '')
);


CREATE INDEX IF NOT EXISTS
    idx_simbad_provenance_type
ON simbad_classification_provenance (
    reported_type
);


CREATE INDEX IF NOT EXISTS
    idx_simbad_provenance_bibcode
ON simbad_classification_provenance (
    bibcode
);


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '006',
    'Create SIMBAD object identities and classification provenance'
);
