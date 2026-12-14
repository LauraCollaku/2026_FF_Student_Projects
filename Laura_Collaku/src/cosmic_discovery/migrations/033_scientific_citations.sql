-- Migration 033: Precise scientific citations.

CREATE TABLE scientific_citations (

    citation_id INTEGER PRIMARY KEY,

    publication_id INTEGER NOT NULL,

    locator_type TEXT NOT NULL
        CHECK (locator_type IN (
            'whole_publication',
            'page',
            'section',
            'table',
            'figure',
            'equation',
            'appendix',
            'dataset',
            'supplement',
            'paragraph',
            'other'
        )),

    locator_value TEXT NOT NULL
        CHECK (length(trim(locator_value)) > 0),

    evidence_summary TEXT NOT NULL
        CHECK (length(trim(evidence_summary)) > 0),

    source_url TEXT,

    source_version TEXT,

    accessed_on TEXT,

    recorded_by TEXT NOT NULL
        CHECK (length(trim(recorded_by)) > 0),

    recorded_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (publication_id)
        REFERENCES scientific_publications(publication_id)
        ON DELETE RESTRICT

);

CREATE INDEX idx_scientific_citations_publication
ON scientific_citations(publication_id);

CREATE TRIGGER protect_scientific_citation_update
BEFORE UPDATE ON scientific_citations
BEGIN
    SELECT RAISE(
        ABORT,
        'Scientific citations are immutable'
    );
END;

CREATE TRIGGER protect_scientific_citation_delete
BEFORE DELETE ON scientific_citations
BEGIN
    SELECT RAISE(
        ABORT,
        'Scientific citations cannot be deleted'
    );
END;

CREATE TRIGGER protect_scientific_citation_replacement
BEFORE INSERT ON scientific_citations
WHEN EXISTS (
    SELECT 1
    FROM scientific_citations
    WHERE citation_id = NEW.citation_id
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Scientific citations cannot be replaced'
    );
END;

CREATE TRIGGER validate_scientific_citation_id
AFTER INSERT ON scientific_citations
WHEN NEW.citation_id <= 0
BEGIN
    SELECT RAISE(
        ABORT,
        'Invalid scientific citation identifier'
    );
END;

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '033',
    'Precise scientific citations'
);
