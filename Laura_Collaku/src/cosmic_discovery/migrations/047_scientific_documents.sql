
CREATE TABLE scientific_documents (

    document_id INTEGER PRIMARY KEY
        CHECK (document_id > 0),

    publication_id INTEGER NOT NULL,

    origin_result_id INTEGER NOT NULL,

    provider TEXT NOT NULL
        CHECK (provider = 'arxiv'),

    versioned_identifier TEXT NOT NULL
        CHECK (length(trim(versioned_identifier)) > 0),

    document_format TEXT NOT NULL
        CHECK (document_format = 'pdf'),

    sha256 TEXT NOT NULL
        CHECK (
            length(sha256) = 64
            AND sha256 NOT GLOB '*[^0-9a-f]*'
        ),

    byte_count INTEGER NOT NULL
        CHECK (byte_count > 0),

    relative_path TEXT NOT NULL,

    retrieval_url TEXT NOT NULL,

    retrieved_at TEXT NOT NULL,

    retrieval_manifest TEXT NOT NULL
        CHECK (
            json_valid(retrieval_manifest)
            AND json_type(retrieval_manifest) = 'object'
        ),

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (
        provider,
        versioned_identifier,
        document_format
    ),

    FOREIGN KEY (publication_id)
        REFERENCES scientific_publications(publication_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (origin_result_id)
        REFERENCES specialized_literature_results(result_id)
        ON DELETE RESTRICT

);


CREATE INDEX idx_scientific_document_publication
ON scientific_documents(publication_id);


-- Require consistency with the original retrieval result.

CREATE TRIGGER validate_scientific_document_identity

BEFORE INSERT ON scientific_documents

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific document publication identity mismatch.'
    )

    WHERE NOT EXISTS (

        SELECT 1

        FROM specialized_literature_results AS result

        JOIN specialized_literature_searches AS search
            ON search.search_id = result.search_id

        WHERE result.result_id = NEW.origin_result_id

          AND result.publication_id = NEW.publication_id

          AND result.versioned_identifier =
              NEW.versioned_identifier

          AND search.provider = NEW.provider

    );


    SELECT RAISE(
        ABORT,
        'Scientific document manifest mismatch.'
    )

    WHERE

        json_extract(
            NEW.retrieval_manifest,
            '$.sha256'
        ) IS NOT NEW.sha256

        OR

        json_extract(
            NEW.retrieval_manifest,
            '$.versioned_identifier'
        ) IS NOT NEW.versioned_identifier

        OR

        json_extract(
            NEW.retrieval_manifest,
            '$.byte_count'
        ) IS NOT NEW.byte_count

        OR

        json_extract(
            NEW.retrieval_manifest,
            '$.provider'
        ) IS NOT NEW.provider

        OR

        json_extract(
            NEW.retrieval_manifest,
            '$.document_format'
        ) IS NOT NEW.document_format

        OR

        json_extract(
            NEW.retrieval_manifest,
            '$.retrieval_url'
        ) IS NOT NEW.retrieval_url

        OR

        json_extract(
            NEW.retrieval_manifest,
            '$.retrieved_at'
        ) IS NOT NEW.retrieved_at;

END;


-- Preserve original scientific document records.

CREATE TRIGGER protect_scientific_document_update

BEFORE UPDATE ON scientific_documents

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific document history is immutable.'
    );

END;


CREATE TRIGGER protect_scientific_document_delete

BEFORE DELETE ON scientific_documents

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific document history is immutable.'
    );

END;


CREATE TRIGGER protect_scientific_document_replacement

BEFORE INSERT ON scientific_documents

WHEN EXISTS (

    SELECT 1

    FROM scientific_documents

    WHERE document_id = NEW.document_id

       OR (

           provider = NEW.provider

           AND versioned_identifier =
               NEW.versioned_identifier

           AND document_format =
               NEW.document_format

       )

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific document history cannot be replaced.'
    );

END;


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '047',
    'Versioned scientific document registry'
);

