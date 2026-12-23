-- shipsite_events: first-party measurement event store (additive; table + indexes only).
-- id is "evt_" + 16 lowercase hex for browser events, "evs_" + 16 lowercase hex
-- for server-only payment events; enforced in application code, not by this schema.
-- No deletion trigger and no cleanup here: any 90-day purge requires separate,
-- explicit owner authorization and must never be a side effect of an insert.
CREATE TABLE IF NOT EXISTS shipsite_events (
  id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  path TEXT NOT NULL,
  props TEXT NOT NULL,
  occurred_at TEXT NOT NULL,
  sid TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_shipsite_events_name ON shipsite_events (name);
CREATE INDEX IF NOT EXISTS idx_shipsite_events_sid ON shipsite_events (sid);
CREATE INDEX IF NOT EXISTS idx_shipsite_events_occurred_at ON shipsite_events (occurred_at);
