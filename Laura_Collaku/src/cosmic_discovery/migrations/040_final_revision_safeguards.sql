

CREATE TRIGGER scientific_citation_revisions_validate_content

BEFORE INSERT ON scientific_citation_revisions

BEGIN

    SELECT CASE

        WHEN NOT EXISTS (
            SELECT 1
            FROM json_each(NEW.corrected_content)
        )

        THEN RAISE(
            ABORT,
            'Empty scientific correction'
        )

    END;

    SELECT CASE

        WHEN EXISTS (
            SELECT 1
            FROM json_each(NEW.corrected_content)
            WHERE key NOT IN ('accessed_on', 'evidence_summary', 'locator_type', 'locator_value', 'source_url', 'source_version')
        )

        THEN RAISE(
            ABORT,
            'Unsupported scientific correction field'
        )

    END;

    SELECT CASE

        WHEN EXISTS (
            SELECT key
            FROM json_each(NEW.corrected_content)
            GROUP BY key
            HAVING COUNT(*) > 1
        )

        THEN RAISE(
            ABORT,
            'Duplicate correction field'
        )

    END;

    SELECT CASE

        WHEN EXISTS (
            SELECT 1
            FROM json_each(NEW.corrected_content)
            WHERE key IN ('evidence_summary', 'locator_type', 'locator_value')
              AND (
                  type <> 'text'
                  OR length(trim(value)) = 0
              )
        )

        THEN RAISE(
            ABORT,
            'Invalid required correction field'
        )

    END;

    SELECT CASE

        WHEN EXISTS (
            SELECT 1
            FROM json_each(NEW.corrected_content)
            WHERE key <> 'confidence_level'
              AND type NOT IN ('text', 'null')
        )

        THEN RAISE(
            ABORT,
            'Invalid correction field type'
        )

    END;

    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM scientific_citation_revisions AS previous

            JOIN json_each(
                previous.corrected_content
            ) AS old_field

            WHERE previous.revision_id =
                  NEW.previous_revision_id

              AND NOT EXISTS (

                  SELECT 1

                  FROM json_each(
                      NEW.corrected_content
                  ) AS new_field

                  WHERE new_field.key = old_field.key

              )

        )

        THEN RAISE(
            ABORT,
            'Correction must preserve previously revised fields'
        )

    END;

END;




CREATE TRIGGER measurement_context_revisions_validate_content

BEFORE INSERT ON measurement_context_revisions

BEGIN

    SELECT CASE

        WHEN NOT EXISTS (
            SELECT 1
            FROM json_each(NEW.corrected_content)
        )

        THEN RAISE(
            ABORT,
            'Empty scientific correction'
        )

    END;

    SELECT CASE

        WHEN EXISTS (
            SELECT 1
            FROM json_each(NEW.corrected_content)
            WHERE key NOT IN ('applicability_notes', 'confidence_level', 'measurement_method', 'model_assumptions', 'physical_model', 'quantity_definition', 'reference_epoch', 'reference_frame', 'spatial_region', 'uncertainty_definition', 'wavelength_band')
        )

        THEN RAISE(
            ABORT,
            'Unsupported scientific correction field'
        )

    END;

    SELECT CASE

        WHEN EXISTS (
            SELECT key
            FROM json_each(NEW.corrected_content)
            GROUP BY key
            HAVING COUNT(*) > 1
        )

        THEN RAISE(
            ABORT,
            'Duplicate correction field'
        )

    END;

    SELECT CASE

        WHEN EXISTS (
            SELECT 1
            FROM json_each(NEW.corrected_content)
            WHERE key IN ('quantity_definition')
              AND (
                  type <> 'text'
                  OR length(trim(value)) = 0
              )
        )

        THEN RAISE(
            ABORT,
            'Invalid required correction field'
        )

    END;

    SELECT CASE

        WHEN EXISTS (
            SELECT 1
            FROM json_each(NEW.corrected_content)
            WHERE key <> 'confidence_level'
              AND type NOT IN ('text', 'null')
        )

        THEN RAISE(
            ABORT,
            'Invalid correction field type'
        )

    END;

    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM measurement_context_revisions AS previous

            JOIN json_each(
                previous.corrected_content
            ) AS old_field

            WHERE previous.revision_id =
                  NEW.previous_revision_id

              AND NOT EXISTS (

                  SELECT 1

                  FROM json_each(
                      NEW.corrected_content
                  ) AS new_field

                  WHERE new_field.key = old_field.key

              )

        )

        THEN RAISE(
            ABORT,
            'Correction must preserve previously revised fields'
        )

    END;

END;




CREATE TRIGGER validate_corrected_citation_locator

BEFORE INSERT ON scientific_citation_revisions

WHEN EXISTS (

    SELECT 1

    FROM json_each(NEW.corrected_content)

    WHERE key = 'locator_type'

      AND value NOT IN (
          'whole_publication',
          'page',
          'section',
          'table',
          'figure',
          'equation',
          'appendix',
          'dataset',
          'supplement',
          'paragraph',
          'other'
      )

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Invalid corrected citation locator'
    );

END;


CREATE TRIGGER validate_corrected_confidence_level

BEFORE INSERT ON measurement_context_revisions

WHEN EXISTS (

    SELECT 1

    FROM json_each(NEW.corrected_content)

    WHERE key = 'confidence_level'

      AND type <> 'null'

      AND (
          type NOT IN ('integer', 'real')
          OR value <= 0
          OR value > 1
      )

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Invalid corrected confidence level'
    );

END;


CREATE TRIGGER reassess_corrected_measurement_context

AFTER INSERT ON measurement_context_revisions

BEGIN

    INSERT INTO measurement_evidence_assessments (

        evidence_id,
        previous_status,
        new_status,
        assessment_reason,
        assessed_by

    )

    SELECT

        e.evidence_id,

        'verified',

        'unverified',

        'Measurement context corrected; '
        || 'scientific reassessment required. '
        || NEW.revision_reason,

        NEW.revised_by

    FROM measurement_citation_evidence AS e

    JOIN measurement_contexts AS c

        ON c.measurement_id = e.measurement_id

    JOIN measurement_evidence_current_status AS s

        ON s.evidence_id = e.evidence_id

    WHERE c.context_id = NEW.context_id

      AND s.current_status = 'verified';

END;


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '040',
    'Final scientific revision safeguards'
);

