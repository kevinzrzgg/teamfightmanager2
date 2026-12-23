-- Additive migration for the site's own D1 database (bound as DB).
-- Creates the shipsite_events table and its read indexes only.
-- Nothing is dropped or altered and no deletion trigger is installed:
-- deleting rows older than 90 days stays a separate step that needs the
-- owner's explicit consent, never part of setup.

CREATE TABLE IF NOT EXISTS shipsite_events (
  -- Browser events written by POST /api/_site/events: "evt_" + 16 lowercase hex.
  -- Server-only funnel rows written by the Worker itself (checkout_started,
  -- checkout_completed, purchase, refund, paid_task, ...): "evs_" + 16 lowercase hex.
  id TEXT PRIMARY KEY CHECK (
    length(id) = 20
    AND (substr(id, 1, 4) = 'evt_' OR substr(id, 1, 4) = 'evs_')
    AND substr(id, 5) GLOB '[0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f][0-9a-f]'
  ),
  -- Lowercase snake_case event name, ^[a-z][a-z0-9_]{1,39}$.
  name TEXT NOT NULL CHECK (
    length(name) BETWEEN 2 AND 40
    AND name GLOB '[a-z][a-z0-9_]*'
  ),
  -- Page path the event happened on.
  path TEXT NOT NULL,
  -- JSON object holding a few short values only (never visitor input).
  props TEXT NOT NULL DEFAULT '{}',
  -- ISO 8601 time written by the server at insert.
  occurred_at TEXT NOT NULL,
  -- Visit id in "session" mode after consent; empty string otherwise.
  sid TEXT NOT NULL DEFAULT ''
);

CREATE INDEX IF NOT EXISTS idx_shipsite_events_occurred_at ON shipsite_events (occurred_at);
CREATE INDEX IF NOT EXISTS idx_shipsite_events_name ON shipsite_events (name, occurred_at);
