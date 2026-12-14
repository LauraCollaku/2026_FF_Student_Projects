
CREATE TRIGGER literature_searches_no_update
BEFORE UPDATE ON literature_searches
BEGIN
    SELECT RAISE(
        ABORT,
        'Historical literature searches are immutable'
    );
END;


CREATE TRIGGER literature_searches_no_delete
BEFORE DELETE ON literature_searches
BEGIN
    SELECT RAISE(
        ABORT,
        'Historical literature searches cannot be deleted'
    );
END;


CREATE TRIGGER literature_searches_no_replace
BEFORE INSERT ON literature_searches
WHEN EXISTS (
    SELECT 1
    FROM literature_searches
    WHERE search_id = NEW.search_id
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Historical literature search already exists'
    );
END;


CREATE TRIGGER literature_results_no_update
BEFORE UPDATE ON literature_search_results
BEGIN
    SELECT RAISE(
        ABORT,
        'Historical literature results are immutable'
    );
END;


CREATE TRIGGER literature_results_no_delete
BEFORE DELETE ON literature_search_results
BEGIN
    SELECT RAISE(
        ABORT,
        'Historical literature results cannot be deleted'
    );
END;


CREATE TRIGGER literature_results_no_replace
BEFORE INSERT ON literature_search_results
WHEN EXISTS (
    SELECT 1
    FROM literature_search_results
    WHERE result_id = NEW.result_id
       OR (
           search_id = NEW.search_id
           AND result_position = NEW.result_position
       )
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Historical literature result already exists'
    );
END;


CREATE TRIGGER literature_search_validate_insert
BEFORE INSERT ON literature_searches
WHEN NEW.result_count > NEW.requested_limit
  OR length(trim(NEW.search_query)) = 0
  OR length(trim(NEW.provider)) = 0
BEGIN
    SELECT RAISE(
        ABORT,
        'Invalid scientific literature search'
    );
END;


CREATE TRIGGER literature_result_validate_insert
BEFORE INSERT ON literature_search_results
WHEN
    (
        NEW.ingestion_status = 'conflict'
        AND NEW.publication_id IS NOT NULL
    )
    OR
    (
        NEW.ingestion_status IN ('registered', 'existing')
        AND NEW.publication_id IS NULL
    )
    OR
    (
        NEW.ingestion_status = 'conflict'
        AND (
            NEW.ingestion_notes IS NULL
            OR length(trim(NEW.ingestion_notes)) = 0
        )
    )
    OR
    length(trim(NEW.provider_identifier)) = 0
    OR
    NEW.result_position > (
        SELECT result_count
        FROM literature_searches
        WHERE search_id = NEW.search_id
    )
BEGIN
    SELECT RAISE(
        ABORT,
        'Inconsistent literature search result'
    );
END;


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '042',
    'Atomic literature ingestion and provenance safeguards'
);

