-- One table, the same in current.db and archive.db.
CREATE TABLE sightings (
  id          INTEGER PRIMARY KEY,   -- given on entry, never used twice
  seen_on     TEXT NOT NULL,         -- the day the bird was seen, 2025-03-09
  entered_at  TEXT NOT NULL,         -- when it was typed in, 2025-03-09 19:42
  observer    TEXT NOT NULL,
  place       TEXT NOT NULL,
  species     TEXT NOT NULL,
  count       INTEGER NOT NULL,
  remark      TEXT,
  reviewed_at TEXT                   -- when a reviewer last corrected it, otherwise empty
);
CREATE INDEX sightings_seen_on ON sightings (seen_on);
CREATE INDEX sightings_species ON sightings (species, seen_on);
