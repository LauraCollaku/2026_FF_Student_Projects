-- Migration 046: Scientific retrieval history protection.

CREATE TRIGGER protect_specialized_literature_searches_update
BEFORE UPDATE ON specialized_literature_searches

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific retrieval history is immutable.'
    );

END;


CREATE TRIGGER protect_specialized_literature_searches_delete
BEFORE DELETE ON specialized_literature_searches

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific retrieval history is immutable.'
    );

END;


CREATE TRIGGER protect_specialized_literature_searches_replacement
BEFORE INSERT ON specialized_literature_searches

WHEN EXISTS (

    SELECT 1

    FROM specialized_literature_searches

    WHERE search_id = NEW.search_id

       OR (retrieval_fingerprint = NEW.retrieval_fingerprint)

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific retrieval history cannot be replaced.'
    );

END;


CREATE TRIGGER protect_specialized_literature_results_update
BEFORE UPDATE ON specialized_literature_results

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific retrieval history is immutable.'
    );

END;


CREATE TRIGGER protect_specialized_literature_results_delete
BEFORE DELETE ON specialized_literature_results

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific retrieval history is immutable.'
    );

END;


CREATE TRIGGER protect_specialized_literature_results_replacement
BEFORE INSERT ON specialized_literature_results

WHEN EXISTS (

    SELECT 1

    FROM specialized_literature_results

    WHERE result_id = NEW.result_id

       OR (
        search_id = NEW.search_id
        AND result_position = NEW.result_position
        )

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific retrieval history cannot be replaced.'
    );

END;


CREATE TRIGGER protect_specialized_literature_screenings_update
BEFORE UPDATE ON specialized_literature_screenings

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific retrieval history is immutable.'
    );

END;


CREATE TRIGGER protect_specialized_literature_screenings_delete
BEFORE DELETE ON specialized_literature_screenings

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific retrieval history is immutable.'
    );

END;


CREATE TRIGGER protect_specialized_literature_screenings_replacement
BEFORE INSERT ON specialized_literature_screenings

WHEN EXISTS (

    SELECT 1

    FROM specialized_literature_screenings

    WHERE screening_id = NEW.screening_id

       OR (
        result_id = NEW.result_id
        AND strategy_key = NEW.strategy_key
        AND screening_version = NEW.screening_version
        )

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Scientific retrieval history cannot be replaced.'
    );

END;


-- Validate the relationship between a retrieval result
-- and its original publication.

CREATE TRIGGER validate_specialized_result_insert

BEFORE INSERT ON specialized_literature_results

BEGIN

    SELECT RAISE(
        ABORT,
        'Result position exceeds reported result count.'
    )

    WHERE NEW.result_position > (

        SELECT result_count

        FROM specialized_literature_searches

        WHERE search_id = NEW.search_id

    );


    SELECT RAISE(
        ABORT,
        'Publication identifier does not match registry.'
    )

    WHERE NOT EXISTS (

        SELECT 1

        FROM publication_identifiers

        WHERE publication_id = NEW.publication_id

          AND identifier_type = 'arxiv'

          AND identifier_value = NEW.provider_identifier

    );


    SELECT RAISE(
        ABORT,
        'Raw publication metadata identity mismatch.'
    )

    WHERE

        json_extract(
            NEW.raw_metadata,
            '$.arxiv_id'
        ) IS NOT NEW.provider_identifier

        OR

        json_extract(
            NEW.raw_metadata,
            '$.versioned_arxiv_id'
        ) IS NOT NEW.versioned_identifier;

END;


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '046',
    'Immutable specialized scientific retrieval history'
);
