
-- Connect astronomical classifications to reusable
-- scientific research topics.

CREATE TABLE classification_research_topics (

    classification_id INTEGER NOT NULL,

    topic_id INTEGER NOT NULL,

    mapping_action TEXT NOT NULL
        CHECK (
            mapping_action IN (
                'include',
                'exclude'
            )
        ),

    applies_to_descendants INTEGER NOT NULL
        DEFAULT 1
        CHECK (
            typeof(applies_to_descendants) = 'integer'
            AND applies_to_descendants IN (0, 1)
        ),

    scientific_rationale TEXT NOT NULL
        CHECK (
            length(trim(scientific_rationale)) > 0
        ),

    created_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (
        classification_id,
        topic_id
    ),

    FOREIGN KEY (classification_id)
        REFERENCES classifications(classification_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (topic_id)
        REFERENCES research_topics(topic_id)
        ON DELETE RESTRICT
);


-- Support reverse lookup from scientific research topics
-- to their associated astronomical classifications.

CREATE INDEX idx_classification_research_topic

ON classification_research_topics(topic_id);


-- Record successful migration.

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '044',
    'Classification-driven scientific research topic mappings'
);

