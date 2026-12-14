
CREATE TABLE literature_searches (

    search_id INTEGER PRIMARY KEY,

    object_id INTEGER NOT NULL
        REFERENCES astronomical_objects(object_id)
        ON DELETE RESTRICT,

    provider TEXT NOT NULL,

    search_query TEXT NOT NULL,

    requested_limit INTEGER NOT NULL
        CHECK (requested_limit BETWEEN 1 AND 100),

    result_count INTEGER NOT NULL
        CHECK (result_count >= 0),

    retrieved_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP

);

CREATE TABLE literature_search_results (

    result_id INTEGER PRIMARY KEY,

    search_id INTEGER NOT NULL
        REFERENCES literature_searches(search_id)
        ON DELETE RESTRICT,

    result_position INTEGER NOT NULL
        CHECK (result_position > 0),

    provider_identifier TEXT NOT NULL,

    publication_id INTEGER
        REFERENCES scientific_publications(publication_id)
        ON DELETE RESTRICT,

    raw_metadata TEXT NOT NULL
        CHECK (
            json_valid(raw_metadata)
            AND json_type(raw_metadata) = 'object'
        ),

    relevance_score INTEGER NOT NULL
        CHECK (relevance_score BETWEEN 0 AND 100),

    ingestion_status TEXT NOT NULL
        CHECK (
            ingestion_status IN (
                'registered',
                'existing',
                'conflict'
            )
        ),

    ingestion_notes TEXT,

    UNIQUE (search_id, result_position)

);

CREATE TABLE entity_publications (

    object_id INTEGER NOT NULL
        REFERENCES astronomical_objects(object_id)
        ON DELETE RESTRICT,

    publication_id INTEGER NOT NULL
        REFERENCES scientific_publications(publication_id)
        ON DELETE RESTRICT,

    relevance_status TEXT NOT NULL
        DEFAULT 'candidate'
        CHECK (
            relevance_status IN (
                'candidate',
                'relevant',
                'irrelevant',
                'uncertain'
            )
        ),

    created_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (object_id, publication_id)

);

CREATE INDEX idx_literature_search_cache

ON literature_searches (
    object_id,
    provider,
    search_query,
    requested_limit,
    retrieved_at
);

CREATE INDEX idx_entity_publication_reverse

ON entity_publications (publication_id);

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '041',
    'Automatic scientific literature discovery'
);

