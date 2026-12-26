CREATE TABLE IF NOT EXISTS swine_animals (
    animal_id         TEXT PRIMARY KEY,
    tag_code          TEXT NOT NULL UNIQUE,
    sex               TEXT NOT NULL CHECK (sex IN ('SOW', 'BOAR', 'GILT', 'BARROW', 'PIGLET')),
    breed_code        TEXT NOT NULL,
    ear_type          TEXT,
    birth_date        TEXT,
    origin_source     TEXT,
    status            TEXT NOT NULL DEFAULT 'ACTIVE',
    notes             TEXT
);

CREATE TABLE IF NOT EXISTS swine_litters (
    litter_id         TEXT PRIMARY KEY,
    sow_id            TEXT NOT NULL REFERENCES swine_animals(animal_id),
    boar_id           TEXT REFERENCES swine_animals(animal_id),
    mating_type       TEXT NOT NULL CHECK (mating_type IN ('NATURAL', 'AI')),
    parity_no         INTEGER NOT NULL CHECK (parity_no >= 1),
    farrow_date       TEXT NOT NULL,
    born_alive        INTEGER NOT NULL CHECK (born_alive >= 0),
    stillborn          INTEGER NOT NULL DEFAULT 0 CHECK (stillborn >= 0),
    weaned_count      INTEGER CHECK (weaned_count >= 0),
    wean_date         TEXT
);

CREATE TABLE IF NOT EXISTS swine_feed_batches (
    batch_id          TEXT PRIMARY KEY,
    pen_code          TEXT NOT NULL,
    feed_type         TEXT NOT NULL,
    brand_or_forage   TEXT NOT NULL,
    weight_kg         REAL NOT NULL CHECK (weight_kg > 0),
    unit_cost_php     REAL NOT NULL DEFAULT 0 CHECK (unit_cost_php >= 0),
    fed_at_utc        TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS swine_weighings (
    weighing_id       TEXT PRIMARY KEY,
    animal_id         TEXT REFERENCES swine_animals(animal_id),
    pen_code          TEXT NOT NULL,
    weight_kg         REAL NOT NULL CHECK (weight_kg > 0),
    weighed_at_utc    TEXT NOT NULL
);
