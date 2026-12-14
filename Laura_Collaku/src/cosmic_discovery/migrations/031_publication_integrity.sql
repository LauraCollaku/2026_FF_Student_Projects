-- Migration 031: Publication identity protection.

CREATE TRIGGER protect_publication_update
BEFORE UPDATE ON scientific_publications
BEGIN
    SELECT RAISE(
        ABORT,
        'Original publication metadata is immutable'
    );
END;

CREATE TRIGGER protect_publication_delete
BEFORE DELETE ON scientific_publications
BEGIN
    SELECT RAISE(
        ABORT,
        'Publications cannot be deleted'
    );
END;

CREATE TRIGGER protect_publication_replacement
BEFORE INSERT ON scientific_publications
WHEN EXISTS (
    SELECT 1
    FROM scientific_publications
    WHERE publication_id = NEW.publication_id
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Publications cannot be replaced'
    );
END;

CREATE TRIGGER validate_publication_id
AFTER INSERT ON scientific_publications
WHEN NEW.publication_id <= 0
BEGIN
    SELECT RAISE(
        ABORT,
        'Invalid publication identifier'
    );
END;

CREATE TRIGGER protect_publication_identifier_update
BEFORE UPDATE ON publication_identifiers
BEGIN
    SELECT RAISE(
        ABORT,
        'Publication identifiers are immutable'
    );
END;

CREATE TRIGGER protect_publication_identifier_delete
BEFORE DELETE ON publication_identifiers
BEGIN
    SELECT RAISE(
        ABORT,
        'Publication identifiers cannot be deleted'
    );
END;

CREATE TRIGGER protect_publication_identifier_replacement
BEFORE INSERT ON publication_identifiers
WHEN EXISTS (
    SELECT 1
    FROM publication_identifiers
    WHERE publication_identifier_id =
          NEW.publication_identifier_id
       OR (
           identifier_type = NEW.identifier_type
           AND identifier_value = NEW.identifier_value
       )
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Publication identifiers cannot be replaced'
    );
END;

CREATE TRIGGER protect_publication_author_update
BEFORE UPDATE ON publication_authors
BEGIN
    SELECT RAISE(
        ABORT,
        'Original publication authorship is immutable'
    );
END;

CREATE TRIGGER protect_publication_author_delete
BEFORE DELETE ON publication_authors
BEGIN
    SELECT RAISE(
        ABORT,
        'Original publication authorship cannot be deleted'
    );
END;

CREATE TRIGGER protect_publication_author_replacement
BEFORE INSERT ON publication_authors
WHEN EXISTS (
    SELECT 1
    FROM publication_authors
    WHERE publication_author_id =
          NEW.publication_author_id
       OR (
           publication_id = NEW.publication_id
           AND author_position = NEW.author_position
       )
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Original publication authorship cannot be replaced'
    );
END;

CREATE TRIGGER require_publication_verification_source
BEFORE INSERT ON publication_verification_history
WHEN NEW.new_status IN (
    'metadata_verified',
    'source_inspected',
    'retracted'
)
AND (
    NEW.verification_url IS NULL
    OR length(trim(NEW.verification_url)) = 0
)
BEGIN
    SELECT RAISE(
        ABORT,
        'Verification source required'
    );
END;

INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '031',
    'Publication identity and integrity protection'
);
