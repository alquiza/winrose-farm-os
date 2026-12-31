CREATE TABLE IF NOT EXISTS herd_batches (
  batch_id TEXT PRIMARY KEY,
  dam_tag TEXT NOT NULL,
  sire_line TEXT NOT NULL,
  parity INT NOT NULL,
  headcount INT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS feed_movements (
  movement_id BIGSERIAL PRIMARY KEY,
  batch_id TEXT REFERENCES herd_batches(batch_id),
  feed_line TEXT NOT NULL,
  kg_used NUMERIC(10,2) NOT NULL,
  recorded_at TIMESTAMPTZ DEFAULT NOW()
);
