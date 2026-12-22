#!/bin/sh
# Tests for the tools, on small databases in a temporary folder.
#
#   sh tests/run.sh
set -u

here=$(cd "$(dirname "$0")/.." && pwd)
tmp=$(mktemp -d "${TMPDIR:-/tmp}/sightings.XXXXXX")
trap 'rm -rf "$tmp"' EXIT
passed=0
failed=0

fresh() {
  rm -f "$tmp/current.db" "$tmp/archive.db"
  sqlite3 "$tmp/current.db" < "$here/schema.sql"
  sqlite3 "$tmp/archive.db" < "$here/schema.sql"
  sqlite3 "$tmp/current.db" "INSERT INTO sightings VALUES
    (11, '2024-05-03', '2024-05-03 19:10', 'Ruth A.', 'North hide', 'Teal', 6, NULL, NULL),
    (12, '2024-05-03', '2024-05-03 20:45', 'Ines B.', 'Mill pond', 'Kingfisher', 1, 'on the sluice', NULL),
    (13, '2024-05-04', '2024-05-04 18:02', 'Ruth A.', 'North hide', 'Teal', 9, NULL, NULL);"
}

check() {   # check NAME EXPECTED ACTUAL
  if [ "$2" = "$3" ]; then
    passed=$((passed + 1))
    echo "ok    $1"
  else
    failed=$((failed + 1))
    echo "FAIL  $1"
    echo "      expected: $2"
    echo "      actual:   $3"
  fi
}

archive() { "$here/tools/archive.sh" "$1" "$tmp/current.db" "$tmp/archive.db" > /dev/null; }
report() { "$here/tools/species-report.sh" "$1" "$tmp/current.db" "$tmp/archive.db" | tr '\t\n' ' ;'; }

fresh
archive 2024-05-03
check "archive.sh copies a sighting with everything in it" \
  "12|2024-05-03|2024-05-03 20:45|Ines B.|Mill pond|Kingfisher|1|on the sluice|" \
  "$(sqlite3 "$tmp/archive.db" "SELECT * FROM sightings WHERE id = 12")"

archive 2024-05-03
archive 2024-05-04
check "archive.sh copies nothing twice" "3 3" \
  "$(sqlite3 -separator ' ' "$tmp/archive.db" "SELECT COUNT(*), COUNT(DISTINCT id) FROM sightings")"

sqlite3 "$tmp/archive.db" "INSERT INTO sightings VALUES
  (3, '2024-01-20', '2024-01-20 17:30', 'Ines B.', 'Mill pond', 'Teal', 20, NULL, NULL);"
check "species-report.sh adds up both databases" "Kingfisher 1 1;Teal 35 3;" "$(report 2024)"

sqlite3 "$tmp/current.db" "UPDATE sightings SET count = 7, reviewed_at = '2024-05-20 21:00' WHERE id = 11;"
check "species-report.sh takes the version in current.db" "Kingfisher 1 1;Teal 36 3;" "$(report 2024)"

echo "$passed passed, $failed failed"
[ "$failed" -eq 0 ]
