-- Persistent explicit primary classification preferences.

CREATE TABLE primary_classification_preferences (

    object_id INTEGER PRIMARY KEY,

    classification_id INTEGER NOT NULL,

    selection_reason TEXT NOT NULL
        CHECK (
            length(trim(selection_reason)) > 0
        ),

    selected_by TEXT NOT NULL
        CHECK (
            length(trim(selected_by)) > 0
        ),

    selected_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (object_id, classification_id)
        REFERENCES classification_claims(
            object_id,
            classification_id
        )
        ON DELETE CASCADE

);


-- Register migration.

INSERT INTO schema_migrations (
    version,
    description
)

VALUES (
    '014',
    'Persistent explicit primary classification preferences'
);
