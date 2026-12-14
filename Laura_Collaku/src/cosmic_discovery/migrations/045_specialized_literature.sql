-- Persistent specialized scientific literature searches.

CREATE TABLE specialized_literature_searches (

    search_id INTEGER PRIMARY KEY,

    object_id INTEGER NOT NULL,

    provider TEXT NOT NULL
        CHECK (provider = 'arxiv'),

    query_key TEXT NOT NULL
        CHECK (length(query_key) = 64),

    search_query TEXT NOT NULL
        CHECK (length(trim(search_query)) > 0),

    retrieval_fingerprint TEXT NOT NULL UNIQUE
        CHECK (length(retrieval_fingerprint) = 64),

    requested_limit INTEGER NOT NULL
        CHECK (requested_limit BETWEEN 1 AND 100),

    result_count INTEGER NOT NULL
        CHECK (
            result_count >= 0
            AND result_count <= requested_limit
        ),

    retrieved_at TEXT NOT NULL,

    search_metadata TEXT NOT NULL
        CHECK (
            json_valid(search_metadata)
            AND json_type(search_metadata) = 'object'
        ),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (object_id)
        REFERENCES astronomical_objects(object_id)
        ON DELETE RESTRICT

);


CREATE TABLE specialized_literature_results (

    result_id INTEGER PRIMARY KEY,

    search_id INTEGER NOT NULL,

    result_position INTEGER NOT NULL
        CHECK (result_position > 0),

    publication_id INTEGER NOT NULL,

    provider_identifier TEXT NOT NULL
        CHECK (length(trim(provider_identifier)) > 0),

    versioned_identifier TEXT NOT NULL
        CHECK (length(trim(versioned_identifier)) > 0),

    raw_metadata TEXT NOT NULL
        CHECK (
            json_valid(raw_metadata)
            AND json_type(raw_metadata) = 'object'
        ),

    UNIQUE (search_id, result_position),

    FOREIGN KEY (search_id)
        REFERENCES specialized_literature_searches(search_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (publication_id)
        REFERENCES scientific_publications(publication_id)
        ON DELETE RESTRICT

);


CREATE TABLE specialized_literature_screenings (

    screening_id INTEGER PRIMARY KEY,

    result_id INTEGER NOT NULL,

    topic_id INTEGER NOT NULL,

    strategy_key TEXT NOT NULL,

    screening_version TEXT NOT NULL,

    research_scope TEXT NOT NULL
        CHECK (
            research_scope IN (
                'scientific_foundations',
                'classification_context',
                'entity_specific'
            )
        ),

    screening_status TEXT NOT NULL
        CHECK (
            screening_status IN (
                'complete_lexical_match',
                'partial_lexical_match',
                'no_lexical_match'
            )
        ),

    strategy_snapshot TEXT NOT NULL
        CHECK (
            json_valid(strategy_snapshot)
            AND json_type(strategy_snapshot) = 'object'
        ),

    assessment TEXT NOT NULL
        CHECK (
            json_valid(assessment)
            AND json_type(assessment) = 'object'
        ),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (
        result_id,
        strategy_key,
        screening_version
    ),

    FOREIGN KEY (result_id)
        REFERENCES specialized_literature_results(result_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (topic_id)
        REFERENCES research_topics(topic_id)
        ON DELETE RESTRICT

);


CREATE INDEX idx_specialized_search_entity_query
ON specialized_literature_searches (
    object_id,
    provider,
    query_key,
    retrieved_at
);


CREATE INDEX idx_specialized_result_publication
ON specialized_literature_results(publication_id);


CREATE INDEX idx_specialized_screening_topic
ON specialized_literature_screenings(
    topic_id,
    research_scope
);


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '045',
    'Persistent specialized scientific literature retrieval'
);
