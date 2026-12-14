-- Migration 036: Bibliographic revision validation.

CREATE TRIGGER validate_publication_revision_transition

BEFORE INSERT ON publication_metadata_revisions

BEGIN

    SELECT CASE

        WHEN NEW.previous_value IS NOT (

            CASE

                WHEN EXISTS (

                    SELECT 1

                    FROM latest_publication_metadata_revisions

                    WHERE publication_id = NEW.publication_id
                      AND field_name = NEW.field_name

                )

                THEN (

                    SELECT revised_value

                    FROM latest_publication_metadata_revisions

                    WHERE publication_id = NEW.publication_id
                      AND field_name = NEW.field_name

                )

                ELSE (

                    SELECT CASE NEW.field_name

                        WHEN 'title' THEN title

                        WHEN 'publication_year'
                            THEN CAST(publication_year AS TEXT)

                        WHEN 'publication_date'
                            THEN publication_date

                        WHEN 'journal_name' THEN journal_name

                        WHEN 'publisher' THEN publisher

                        WHEN 'volume' THEN volume

                        WHEN 'issue' THEN issue

                        WHEN 'pages' THEN pages

                        WHEN 'abstract' THEN abstract

                        WHEN 'publication_type'
                            THEN publication_type

                        WHEN 'peer_review_status'
                            THEN peer_review_status

                    END

                    FROM scientific_publications

                    WHERE publication_id = NEW.publication_id

                )

            END

        )

        THEN RAISE(
            ABORT,
            'Invalid bibliographic revision transition'
        )

    END;

    SELECT CASE

        WHEN NEW.field_name IN (
            'title',
            'publication_type',
            'peer_review_status'
        )

        AND (
            NEW.revised_value IS NULL
            OR length(trim(NEW.revised_value)) = 0
        )

        THEN RAISE(
            ABORT,
            'Required bibliographic metadata cannot be removed'
        )

    END;

    SELECT CASE

        WHEN NEW.field_name = 'publication_year'

        AND NEW.revised_value IS NOT NULL

        AND (
            CAST(NEW.revised_value AS INTEGER)
                NOT BETWEEN 1 AND 9999

            OR CAST(
                CAST(NEW.revised_value AS INTEGER)
                AS TEXT
            ) <> NEW.revised_value
        )

        THEN RAISE(
            ABORT,
            'Invalid revised publication year'
        )

    END;

    SELECT CASE

        WHEN NEW.field_name = 'publication_type'

        AND NEW.revised_value NOT IN (
            'journal_article',
            'review_article',
            'preprint',
            'textbook',
            'conference_paper',
            'catalogue',
            'technical_report',
            'thesis',
            'institutional_resource'
        )

        THEN RAISE(
            ABORT,
            'Invalid revised publication type'
        )

    END;

    SELECT CASE

        WHEN NEW.field_name = 'peer_review_status'

        AND NEW.revised_value NOT IN (
            'unknown',
            'peer_reviewed',
            'not_peer_reviewed',
            'not_applicable'
        )

        THEN RAISE(
            ABORT,
            'Invalid revised peer-review status'
        )

    END;

END;

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '036',
    'Bibliographic revision transition validation'
);
