-- Migration 032: Auditable bibliographic revisions.

CREATE TABLE publication_metadata_revisions (

    revision_id INTEGER PRIMARY KEY,

    publication_id INTEGER NOT NULL,

    field_name TEXT NOT NULL
        CHECK (field_name IN (
            'title',
            'publication_year',
            'publication_date',
            'journal_name',
            'publisher',
            'volume',
            'issue',
            'pages',
            'abstract',
            'publication_type',
            'peer_review_status'
        )),

    previous_value TEXT,

    revised_value TEXT,

    revision_reason TEXT NOT NULL
        CHECK (length(trim(revision_reason)) > 0),

    revised_by TEXT NOT NULL
        CHECK (length(trim(revised_by)) > 0),

    source_url TEXT NOT NULL
        CHECK (length(trim(source_url)) > 0),

    recorded_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CHECK (previous_value IS NOT revised_value),

    FOREIGN KEY (publication_id)
        REFERENCES scientific_publications(publication_id)
        ON DELETE RESTRICT

);

CREATE INDEX idx_publication_metadata_revisions
ON publication_metadata_revisions (
    publication_id,
    field_name,
    revision_id
);

CREATE VIEW latest_publication_metadata_revisions AS

SELECT r.*

FROM publication_metadata_revisions AS r

WHERE r.revision_id = (

    SELECT MAX(h.revision_id)

    FROM publication_metadata_revisions AS h

    WHERE h.publication_id = r.publication_id
      AND h.field_name = r.field_name

);

CREATE TRIGGER protect_publication_revision_update
BEFORE UPDATE ON publication_metadata_revisions
BEGIN
    SELECT RAISE(
        ABORT,
        'Publication revision history is immutable'
    );
END;

CREATE TRIGGER protect_publication_revision_delete
BEFORE DELETE ON publication_metadata_revisions
BEGIN
    SELECT RAISE(
        ABORT,
        'Publication revision history is immutable'
    );
END;

CREATE TRIGGER protect_publication_revision_replacement
BEFORE INSERT ON publication_metadata_revisions
WHEN EXISTS (
    SELECT 1
    FROM publication_metadata_revisions
    WHERE revision_id = NEW.revision_id
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Publication revisions cannot be replaced'
    );
END;

CREATE TRIGGER validate_publication_revision_order
AFTER INSERT ON publication_metadata_revisions
WHEN NEW.revision_id <= 0
OR EXISTS (
    SELECT 1
    FROM publication_metadata_revisions
    WHERE revision_id > NEW.revision_id
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Invalid publication revision order'
    );
END;

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '032',
    'Auditable bibliographic revisions'
);
