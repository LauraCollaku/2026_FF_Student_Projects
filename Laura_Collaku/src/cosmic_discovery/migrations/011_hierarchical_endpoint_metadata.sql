-- Migration 011
-- Preserve metadata of hierarchical relationship endpoints.

ALTER TABLE simbad_hierarchical_links
ADD COLUMN child_name TEXT;

ALTER TABLE simbad_hierarchical_links
ADD COLUMN child_type TEXT;

ALTER TABLE simbad_hierarchical_links
ADD COLUMN parent_name TEXT;

ALTER TABLE simbad_hierarchical_links
ADD COLUMN parent_type TEXT;


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '011',
    'Preserve hierarchical relationship endpoint metadata'
);
