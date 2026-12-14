
-- Migration 010
-- Preserve archive-reported hierarchical associations.

CREATE TABLE IF NOT EXISTS simbad_hierarchical_links (

    link_id INTEGER PRIMARY KEY,

    child_oid INTEGER NOT NULL
        CHECK (child_oid > 0),

    parent_oid INTEGER NOT NULL
        CHECK (parent_oid > 0),

    membership_probability INTEGER
        CHECK (
            membership_probability IS NULL
            OR membership_probability BETWEEN 0 AND 100
        ),

    link_bibcode TEXT,

    source_server TEXT NOT NULL
        CHECK (LENGTH(TRIM(source_server)) > 0),

    retrieved_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP
);


CREATE UNIQUE INDEX IF NOT EXISTS
idx_simbad_hierarchical_link_unique

ON simbad_hierarchical_links (
    child_oid,
    parent_oid,
    COALESCE(membership_probability, -1),
    COALESCE(link_bibcode, ''),
    source_server
);


CREATE INDEX IF NOT EXISTS idx_simbad_link_child

ON simbad_hierarchical_links(child_oid);


CREATE INDEX IF NOT EXISTS idx_simbad_link_parent

ON simbad_hierarchical_links(parent_oid);


CREATE INDEX IF NOT EXISTS idx_simbad_link_membership

ON simbad_hierarchical_links(membership_probability);


CREATE INDEX IF NOT EXISTS idx_simbad_link_bibcode

ON simbad_hierarchical_links(link_bibcode);


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '010',
    'Create raw SIMBAD hierarchical relationship storage'
);
