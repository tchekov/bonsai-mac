#!/bin/sh
# Prints how many birds of each species were counted in a year, and in how many sightings.
#
#   tools/species-report.sh YEAR [CURRENT_DB ARCHIVE_DB]
set -eu

if [ $# -lt 1 ]; then
  echo "usage: tools/species-report.sh YEAR [CURRENT_DB ARCHIVE_DB]" >&2
  exit 2
fi
here=$(cd "$(dirname "$0")/.." && pwd)
year=$1
current=${2:-$here/current.db}
archive=${3:-$here/archive.db}

sqlite3 -bail -separator '	' "$current" <<SQL
ATTACH '$archive' AS archive;
WITH every AS (
  SELECT id, seen_on, species, count FROM main.sightings
  UNION ALL
  SELECT id, seen_on, species, count FROM archive.sightings
  WHERE id NOT IN (SELECT id FROM main.sightings)
)
SELECT species, SUM(count), COUNT(*)
FROM every
WHERE seen_on BETWEEN '$year-01-01' AND '$year-12-31'
GROUP BY species
ORDER BY species;
SQL
