-- Migration 012: Scientific taxonomy foundation

-- Introduce controlled scientific classification dimensions.
ALTER TABLE classifications
ADD COLUMN classification_dimension TEXT
CHECK (
    classification_dimension IN (
        'physical_nature',
        'physical_subtype',
        'morphology',
        'evolutionary_stage',
        'observational_characteristic',
        'system_configuration'
    )
);

-- Represent hierarchical relationships between classifications.
CREATE TABLE classification_hierarchy (

    parent_classification_id INTEGER NOT NULL,

    child_classification_id INTEGER NOT NULL,

    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (
        parent_classification_id,
        child_classification_id
    ),

    FOREIGN KEY (parent_classification_id)
        REFERENCES classifications(classification_id)
        ON DELETE RESTRICT,

    FOREIGN KEY (child_classification_id)
        REFERENCES classifications(classification_id)
        ON DELETE RESTRICT,

    CHECK (
        parent_classification_id != child_classification_id
    )
);

-- Optimize reverse hierarchy traversal.
CREATE INDEX idx_classification_hierarchy_child
ON classification_hierarchy(child_classification_id);

-- Optimize classification dimension queries.
CREATE INDEX idx_classification_dimension
ON classifications(classification_dimension);

-- Prevent circular classification hierarchies.
CREATE TRIGGER prevent_classification_cycle
BEFORE INSERT ON classification_hierarchy
BEGIN

    SELECT RAISE(
        ABORT,
        'Classification hierarchy cannot contain cycles.'
    )
    WHERE EXISTS (

        WITH RECURSIVE descendants(classification_id) AS (

            SELECT NEW.child_classification_id

            UNION

            SELECT hierarchy.child_classification_id

            FROM classification_hierarchy AS hierarchy

            JOIN descendants
                ON hierarchy.parent_classification_id
                = descendants.classification_id
        )

        SELECT 1

        FROM descendants

        WHERE classification_id
            = NEW.parent_classification_id
    );

END;

-- Hierarchical links must be replaced rather than updated.
-- This ensures all new links undergo cycle validation.
CREATE TRIGGER prevent_classification_hierarchy_update
BEFORE UPDATE ON classification_hierarchy
BEGIN

    SELECT RAISE(
        ABORT,
        'Delete and recreate classification hierarchy links.'
    );

END;

-- Record successful migration.
INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '012',
    'Scientific taxonomy foundation'
);
