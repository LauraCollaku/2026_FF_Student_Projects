-- Migration 038: Scientific record correction histories.

CREATE TABLE scientific_citation_revisions (

    revision_id INTEGER PRIMARY KEY,

    citation_id INTEGER NOT NULL,

    previous_revision_id INTEGER,

    corrected_content TEXT NOT NULL
        CHECK (
            json_valid(corrected_content)
            AND json_type(corrected_content) = 'object'
        ),

    revision_reason TEXT NOT NULL
        CHECK (length(trim(revision_reason)) > 0),

    revised_by TEXT NOT NULL
        CHECK (length(trim(revised_by)) > 0),

    source_url TEXT NOT NULL
        CHECK (length(trim(source_url)) > 0),

    recorded_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (revision_id, citation_id),

    FOREIGN KEY (citation_id)
        REFERENCES scientific_citations(citation_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (previous_revision_id, citation_id)
        REFERENCES scientific_citation_revisions(
            revision_id,
            citation_id
        )
        ON DELETE RESTRICT

);

CREATE TABLE measurement_context_revisions (

    revision_id INTEGER PRIMARY KEY,

    context_id INTEGER NOT NULL,

    previous_revision_id INTEGER,

    corrected_content TEXT NOT NULL
        CHECK (
            json_valid(corrected_content)
            AND json_type(corrected_content) = 'object'
        ),

    revision_reason TEXT NOT NULL
        CHECK (length(trim(revision_reason)) > 0),

    revised_by TEXT NOT NULL
        CHECK (length(trim(revised_by)) > 0),

    source_url TEXT NOT NULL
        CHECK (length(trim(source_url)) > 0),

    recorded_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (revision_id, context_id),

    FOREIGN KEY (context_id)
        REFERENCES measurement_contexts(context_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (previous_revision_id, context_id)
        REFERENCES measurement_context_revisions(
            revision_id,
            context_id
        )
        ON DELETE RESTRICT

);

CREATE INDEX idx_citation_revision_history

ON scientific_citation_revisions (
    citation_id,
    revision_id
);

CREATE INDEX idx_context_revision_history

ON measurement_context_revisions (
    context_id,
    revision_id
);

CREATE VIEW latest_scientific_citation_revisions AS

SELECT r.*

FROM scientific_citation_revisions AS r

WHERE r.revision_id = (

    SELECT MAX(h.revision_id)

    FROM scientific_citation_revisions AS h

    WHERE h.citation_id = r.citation_id

);

CREATE VIEW latest_measurement_context_revisions AS

SELECT r.*

FROM measurement_context_revisions AS r

WHERE r.revision_id = (

    SELECT MAX(h.revision_id)

    FROM measurement_context_revisions AS h

    WHERE h.context_id = r.context_id

);

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '038',
    'Scientific citation and context correction histories'
);
