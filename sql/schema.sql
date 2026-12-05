-- Payments schema for the FDE SQL drills (SQLite dialect; notes in each answer on Snowflake or Postgres).
-- Grain: one row per merchant / payment / refund / settled payment.
CREATE TABLE merchants (
  merchant_id INTEGER PRIMARY KEY,
  name        TEXT NOT NULL,
  country     TEXT NOT NULL
);
CREATE TABLE payments (
  payment_id   INTEGER PRIMARY KEY,
  merchant_id  INTEGER NOT NULL REFERENCES merchants(merchant_id),
  amount_cents INTEGER NOT NULL,
  currency     TEXT NOT NULL,
  status       TEXT NOT NULL CHECK (status IN ('succeeded', 'failed', 'pending')),
  processor    TEXT NOT NULL,
  created_at   TEXT NOT NULL            -- 'YYYY-MM-DD HH:MM:SS', UTC
);
CREATE TABLE refunds (
  refund_id    INTEGER PRIMARY KEY,
  payment_id   INTEGER NOT NULL REFERENCES payments(payment_id),
  amount_cents INTEGER NOT NULL,
  created_at   TEXT NOT NULL
);
CREATE TABLE settlements (
  payment_id   INTEGER PRIMARY KEY REFERENCES payments(payment_id),
  settled_at   TEXT NOT NULL,
  amount_cents INTEGER NOT NULL
);
