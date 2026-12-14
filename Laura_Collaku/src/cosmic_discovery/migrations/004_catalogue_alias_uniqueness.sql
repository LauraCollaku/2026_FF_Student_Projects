
-- Migration 004: Scope catalogue alias uniqueness to each catalogue.

DROP INDEX IF EXISTS idx_unique_catalogue_alias;

CREATE UNIQUE INDEX IF NOT EXISTS
idx_unique_catalogue_alias
ON catalogue_aliases(catalogue_id, LOWER(TRIM(alias)));

INSERT INTO schema_migrations (version, description)
VALUES (
    '004',
    'Scope catalogue alias uniqueness to individual catalogues'
);
