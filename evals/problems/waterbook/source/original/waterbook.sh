#!/bin/sh
# waterbook.sh REPORT DIR: print one report of the water book.
#
# DIR holds the eight files the committee keeps, all with a header line and tabs
# between the fields: people, plots, leases, meters, readings, duties, closed and
# credit, each ending in .tsv. Everything happens in a database in memory.

here=$(CDPATH= cd "$(dirname "$0")" && pwd) || exit 1

usage() {
    echo "usage: waterbook.sh REPORT DIR" >&2
    echo "reports: plots leases duties usage monthly losses shares credit" >&2
    exit 2
}

[ $# -eq 2 ] || usage
report=$1
dir=$2

case $report in
    plots|leases|duties|usage|monthly|losses|shares|credit) ;;
    *) usage ;;
esac

for name in people plots leases meters readings duties closed credit; do
    if [ ! -f "$dir/$name.tsv" ]; then
        echo "waterbook: $dir/$name.tsv is missing" >&2
        exit 1
    fi
done

# load.sql imports the files by name, so sqlite3 has to run in their folder.
cd "$dir" || exit 1
cat "$here/schema.sql" "$here/load.sql" "$here/common.sql" "$here/reports/$report.sql" |
    sqlite3 -batch -bail -init /dev/null :memory:
