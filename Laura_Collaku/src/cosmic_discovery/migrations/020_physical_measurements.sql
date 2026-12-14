-- Migration 020: Scientific physical measurements
--
-- Store numerical astronomical measurements with units,
-- uncertainties, provenance and preferred-value selection.


CREATE TABLE physical_quantities (

    quantity_id INTEGER PRIMARY KEY,

    quantity_name TEXT NOT NULL UNIQUE
        CHECK (length(trim(quantity_name)) > 0),

    physical_dimension TEXT NOT NULL
        CHECK (length(trim(physical_dimension)) > 0),

    description TEXT NOT NULL,

    UNIQUE (
        quantity_id,
        physical_dimension
    )
);


CREATE TABLE measurement_units (

    unit_id INTEGER PRIMARY KEY,

    unit_symbol TEXT NOT NULL UNIQUE
        CHECK (length(trim(unit_symbol)) > 0),

    unit_name TEXT NOT NULL
        CHECK (length(trim(unit_name)) > 0),

    physical_dimension TEXT NOT NULL
        CHECK (length(trim(physical_dimension)) > 0),

    astropy_unit TEXT NOT NULL,

    UNIQUE (
        unit_id,
        physical_dimension
    )
);


CREATE TABLE physical_measurements (

    measurement_id INTEGER PRIMARY KEY,

    object_id INTEGER NOT NULL,

    quantity_id INTEGER NOT NULL,

    unit_id INTEGER NOT NULL,

    physical_dimension TEXT NOT NULL,

    measurement_value REAL NOT NULL
        CHECK (
            typeof(measurement_value) IN ('real', 'integer')
            AND abs(measurement_value) <= 1.7976931348623157e308
        ),

    uncertainty_lower REAL
        CHECK (
            uncertainty_lower IS NULL
            OR (
                typeof(uncertainty_lower) IN ('real', 'integer')
                AND uncertainty_lower >= 0
                AND uncertainty_lower <= 1.7976931348623157e308
            )
        ),

    uncertainty_upper REAL
        CHECK (
            uncertainty_upper IS NULL
            OR (
                typeof(uncertainty_upper) IN ('real', 'integer')
                AND uncertainty_upper >= 0
                AND uncertainty_upper <= 1.7976931348623157e308
            )
        ),

    measurement_qualifier TEXT NOT NULL
        DEFAULT 'estimate'

        CHECK (
            measurement_qualifier IN (
                'estimate',
                'upper_limit',
                'lower_limit'
            )
        ),

    source_name TEXT NOT NULL
        CHECK (length(trim(source_name)) > 0),

    source_url TEXT,

    bibcode TEXT,

    doi TEXT,

    measurement_method TEXT,

    observation_date TEXT,

    notes TEXT,

    created_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    CHECK (
        measurement_qualifier = 'estimate'
        OR (
            uncertainty_lower IS NULL
            AND uncertainty_upper IS NULL
        )
    ),

    FOREIGN KEY (object_id)

        REFERENCES astronomical_objects(object_id)

        ON DELETE RESTRICT,

    FOREIGN KEY (
        quantity_id,
        physical_dimension
    )

        REFERENCES physical_quantities(
            quantity_id,
            physical_dimension
        )

        ON DELETE RESTRICT,

    FOREIGN KEY (
        unit_id,
        physical_dimension
    )

        REFERENCES measurement_units(
            unit_id,
            physical_dimension
        )

        ON DELETE RESTRICT,

    UNIQUE (
        measurement_id,
        object_id,
        quantity_id
    )
);


CREATE INDEX idx_physical_measurements_object_quantity

ON physical_measurements (
    object_id,
    quantity_id
);


CREATE INDEX idx_physical_measurements_bibcode

ON physical_measurements (
    bibcode
);


CREATE TABLE preferred_measurements (

    object_id INTEGER NOT NULL,

    quantity_id INTEGER NOT NULL,

    measurement_id INTEGER NOT NULL,

    selection_reason TEXT NOT NULL
        CHECK (length(trim(selection_reason)) > 0),

    selected_by TEXT NOT NULL
        CHECK (length(trim(selected_by)) > 0),

    selected_at TEXT NOT NULL
        DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (
        object_id,
        quantity_id
    ),

    FOREIGN KEY (
        measurement_id,
        object_id,
        quantity_id
    )

        REFERENCES physical_measurements(
            measurement_id,
            object_id,
            quantity_id
        )

        ON DELETE RESTRICT
);


INSERT INTO schema_migrations (
    version,
    description
)
VALUES (
    '020',
    'Introduce scientific physical measurement infrastructure'
);
