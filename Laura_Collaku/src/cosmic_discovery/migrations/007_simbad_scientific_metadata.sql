
-- Migration 007
-- Store SIMBAD astrometry, identifiers and classifications.

CREATE TABLE IF NOT EXISTS simbad_astrometry (

    simbad_oid INTEGER PRIMARY KEY,

    ra_deg REAL,
    dec_deg REAL,

    error_major_mas REAL,
    error_minor_mas REAL,
    error_angle_deg REAL,

    wavelength TEXT,
    bibcode TEXT,

    retrieved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CHECK (
        (ra_deg IS NULL AND dec_deg IS NULL)
        OR
        (
            ra_deg IS NOT NULL
            AND dec_deg IS NOT NULL
            AND ra_deg >= 0
            AND ra_deg < 360
            AND dec_deg >= -90
            AND dec_deg <= 90
        )
    ),

    CHECK (
        error_major_mas IS NULL
        OR error_major_mas >= 0
    ),

    CHECK (
        error_minor_mas IS NULL
        OR error_minor_mas >= 0
    ),

    FOREIGN KEY (simbad_oid)
        REFERENCES simbad_objects(simbad_oid)
        ON DELETE CASCADE
);


CREATE TABLE IF NOT EXISTS simbad_identifiers (

    identifier_id INTEGER PRIMARY KEY,

    simbad_oid INTEGER NOT NULL,

    identifier TEXT NOT NULL
        CHECK (LENGTH(TRIM(identifier)) > 0),

    retrieved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (simbad_oid, identifier),

    FOREIGN KEY (simbad_oid)
        REFERENCES simbad_objects(simbad_oid)
        ON DELETE CASCADE
);


CREATE INDEX IF NOT EXISTS idx_simbad_identifiers_value
ON simbad_identifiers(identifier);


CREATE TABLE IF NOT EXISTS simbad_associated_classifications (

    simbad_oid INTEGER NOT NULL,

    otype TEXT NOT NULL COLLATE BINARY
        CHECK (LENGTH(TRIM(otype)) > 0),

    retrieved_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (simbad_oid, otype),

    FOREIGN KEY (simbad_oid)
        REFERENCES simbad_objects(simbad_oid)
        ON DELETE CASCADE
);


CREATE INDEX IF NOT EXISTS idx_simbad_associated_otype
ON simbad_associated_classifications(otype);


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '007',
    'Store SIMBAD astrometry, identifiers and associated classifications'
);
