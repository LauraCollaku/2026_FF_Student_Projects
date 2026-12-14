-- Migration 030: Publication verification history.

CREATE TABLE publication_verification_history (

    verification_id INTEGER PRIMARY KEY,

    publication_id INTEGER NOT NULL,

    previous_status TEXT NOT NULL
        CHECK (previous_status IN (
            'unverified',
            'metadata_verified',
            'source_inspected',
            'disputed',
            'retracted'
        )),

    new_status TEXT NOT NULL
        CHECK (new_status IN (
            'unverified',
            'metadata_verified',
            'source_inspected',
            'disputed',
            'retracted'
        )),

    verification_reason TEXT NOT NULL
        CHECK (length(trim(verification_reason)) > 0),

    verified_by TEXT NOT NULL
        CHECK (length(trim(verified_by)) > 0),

    verification_url TEXT,

    recorded_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CHECK (previous_status <> new_status),

    FOREIGN KEY (publication_id)
        REFERENCES scientific_publications(publication_id)
        ON DELETE RESTRICT

);


CREATE INDEX idx_publication_verification_history
ON publication_verification_history (
    publication_id,
    verification_id
);


CREATE VIEW publication_current_status AS

SELECT

    p.publication_id,

    COALESCE(
        h.new_status,
        'unverified'
    ) AS current_status,

    h.verification_id,

    h.verification_reason,

    h.verified_by,

    h.verification_url,

    h.recorded_at AS verified_at

FROM scientific_publications AS p

LEFT JOIN publication_verification_history AS h

ON h.verification_id = (

    SELECT MAX(v.verification_id)

    FROM publication_verification_history AS v

    WHERE v.publication_id = p.publication_id

);


CREATE TRIGGER validate_publication_verification_transition

BEFORE INSERT ON publication_verification_history

BEGIN

    SELECT CASE

        WHEN NEW.previous_status IS NOT (

            SELECT current_status

            FROM publication_current_status

            WHERE publication_id = NEW.publication_id

        )

        THEN RAISE(
            ABORT,
            'Invalid publication verification transition'
        )

    END;


    SELECT CASE

        WHEN EXISTS (

            SELECT 1

            FROM publication_verification_history

            WHERE verification_id = NEW.verification_id

        )

        THEN RAISE(
            ABORT,
            'Verification history cannot be replaced'
        )

    END;

END;


CREATE TRIGGER validate_publication_verification_order

AFTER INSERT ON publication_verification_history

WHEN NEW.verification_id <= 0

OR EXISTS (

    SELECT 1

    FROM publication_verification_history

    WHERE verification_id > NEW.verification_id

)

BEGIN

    SELECT RAISE(
        ABORT,
        'Invalid verification history identifier'
    );

END;


CREATE TRIGGER protect_publication_verification_update

BEFORE UPDATE ON publication_verification_history

BEGIN

    SELECT RAISE(
        ABORT,
        'Publication verification history is immutable'
    );

END;


CREATE TRIGGER protect_publication_verification_delete

BEFORE DELETE ON publication_verification_history

BEGIN

    SELECT RAISE(
        ABORT,
        'Publication verification history is immutable'
    );

END;


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '030',
    'Scientific publication verification history'
);
