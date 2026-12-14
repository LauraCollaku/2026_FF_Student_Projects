
-- Scientific research domains.

CREATE TABLE research_domains (

    domain_id INTEGER PRIMARY KEY,

    domain_key TEXT NOT NULL UNIQUE
        CHECK (length(trim(domain_key)) > 0),

    domain_name TEXT NOT NULL UNIQUE
        CHECK (length(trim(domain_name)) > 0),

    description TEXT NOT NULL
        CHECK (length(trim(description)) > 0),

    created_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP
);


-- Reusable scientific research topics.

CREATE TABLE research_topics (

    topic_id INTEGER PRIMARY KEY,

    topic_key TEXT NOT NULL UNIQUE
        CHECK (length(trim(topic_key)) > 0),

    topic_name TEXT NOT NULL UNIQUE
        CHECK (length(trim(topic_name)) > 0),

    description TEXT NOT NULL
        CHECK (length(trim(description)) > 0),

    created_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP
);


-- A research topic may belong to multiple disciplines.

CREATE TABLE research_topic_domains (

    topic_id INTEGER NOT NULL,

    domain_id INTEGER NOT NULL,

    PRIMARY KEY (topic_id, domain_id),

    FOREIGN KEY (topic_id)
        REFERENCES research_topics(topic_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (domain_id)
        REFERENCES research_domains(domain_id)
        ON DELETE RESTRICT
);


-- Search terminology associated with each topic.

CREATE TABLE research_topic_keywords (

    keyword_id INTEGER PRIMARY KEY,

    topic_id INTEGER NOT NULL,

    keyword TEXT NOT NULL COLLATE NOCASE
        CHECK (length(trim(keyword)) > 0),

    UNIQUE (topic_id, keyword),

    FOREIGN KEY (topic_id)
        REFERENCES research_topics(topic_id)
        ON DELETE RESTRICT
);


CREATE INDEX idx_research_topic_domains_domain
ON research_topic_domains(domain_id);


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '043',
    'Reusable scientific research topic registry'
);

