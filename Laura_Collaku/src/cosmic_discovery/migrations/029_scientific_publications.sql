-- Migration 029: Scientific publication registry.

CREATE TABLE scientific_publications (

    publication_id INTEGER PRIMARY KEY,

    title TEXT NOT NULL
        CHECK (length(trim(title)) > 0),

    publication_type TEXT NOT NULL
        CHECK (publication_type IN (
            'journal_article',
            'review_article',
            'preprint',
            'textbook',
            'conference_paper',
            'catalogue',
            'technical_report',
            'thesis',
            'institutional_resource'
        )),

    publication_year INTEGER
        CHECK (
            publication_year IS NULL
            OR publication_year BETWEEN 1 AND 9999
        ),

    publication_date TEXT,

    journal_name TEXT,

    publisher TEXT,

    volume TEXT,

    issue TEXT,

    pages TEXT,

    abstract TEXT,

    peer_review_status TEXT NOT NULL
        DEFAULT 'unknown'
        CHECK (peer_review_status IN (
            'unknown',
            'peer_reviewed',
            'not_peer_reviewed',
            'not_applicable'
        )),

    created_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP

);


CREATE TABLE publication_identifiers (

    publication_identifier_id INTEGER PRIMARY KEY,

    publication_id INTEGER NOT NULL,

    identifier_type TEXT NOT NULL
        CHECK (identifier_type IN (
            'doi',
            'bibcode',
            'arxiv',
            'isbn',
            'url',
            'other'
        )),

    identifier_value TEXT NOT NULL
        CHECK (length(trim(identifier_value)) > 0),

    UNIQUE (
        identifier_type,
        identifier_value
    ),

    FOREIGN KEY (publication_id)
        REFERENCES scientific_publications(publication_id)
        ON DELETE RESTRICT

);


CREATE TABLE publication_authors (

    publication_author_id INTEGER PRIMARY KEY,

    publication_id INTEGER NOT NULL,

    author_position INTEGER NOT NULL
        CHECK (author_position > 0),

    author_name TEXT NOT NULL
        CHECK (length(trim(author_name)) > 0),

    orcid TEXT,

    affiliation TEXT,

    UNIQUE (
        publication_id,
        author_position
    ),

    FOREIGN KEY (publication_id)
        REFERENCES scientific_publications(publication_id)
        ON DELETE RESTRICT

);


CREATE INDEX idx_publications_year
ON scientific_publications(publication_year);


CREATE INDEX idx_publication_identifiers_publication
ON publication_identifiers(publication_id);


CREATE INDEX idx_publication_authors_publication
ON publication_authors(publication_id);


CREATE INDEX idx_publication_author_name
ON publication_authors(author_name);


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '029',
    'Scientific publication registry'
);
