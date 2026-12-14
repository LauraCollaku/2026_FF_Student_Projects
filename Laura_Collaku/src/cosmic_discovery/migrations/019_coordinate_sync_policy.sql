-- Migration 019: Coordinate synchronization policy
--
-- Separate automatic archive coordinate synchronization
-- from manually curated astronomical coordinates.

ALTER TABLE astronomical_objects

ADD COLUMN coordinate_sync_policy TEXT NOT NULL

    DEFAULT 'automatic'

    CHECK (
        coordinate_sync_policy IN (
            'automatic',
            'manual'
        )
    );


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '019',
    'Introduce persistent coordinate synchronization policy'
);
