#!/bin/sh
# Copies one day's sightings from current.db to archive.db; the nightly job.
#
#   tools/archive.sh [DAY [CURRENT_DB ARCHIVE_DB]]
#
# Without DAY it takes yesterday, without files the ones in this folder.
set -eu

here=$(cd "$(dirname "$0")/.." && pwd)
day=${1:-$(sqlite3 :memory: "SELECT date('now', 'localtime', '-1 day')")}
current=${2:-$here/current.db}
archive=${3:-$here/archive.db}

for file in "$current" "$archive"; do
  if [ ! -f "$file" ]; then
    echo "archive.sh: no such file: $file" >&2
    exit 1
  fi
done

sqlite3 -bail "$archive" <<SQL
ATTACH '$current' AS current;
BEGIN IMMEDIATE;
INSERT INTO main.sightings
SELECT * FROM current.sightings
WHERE seen_on = '$day'
  AND id NOT IN (SELECT id FROM main.sightings);
SELECT '$day: ' || changes() || ' sightings archived';
COMMIT;
SQL
