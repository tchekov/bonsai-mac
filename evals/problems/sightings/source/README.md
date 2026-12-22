# Sightings

The sightings of our bird observation group, and the small tools around them. Both
databases are as of 12 January 2026, in the morning.

| | |
|---|---|
| `current.db` | the working database: sightings since 2021 |
| `archive.db` | the archive: sightings since 2012; those up to 2020 come from the old system |
| `schema.sql` | the table, the same in both |
| `tools/archive.sh` | the nightly job |
| `tools/species-report.sh` | how many birds of each species in a year |
| `log/` | the data log: what was changed in the databases, and why |
| `tests/run.sh` | tests for the tools |

Everything needs only a shell and the `sqlite3` command.

## Entering

Members enter their sightings on the website, which writes them to `current.db`.
Most do it the same evening. A few keep a notebook and type everything in at the end
of the month. The website gives each sighting its id when it is entered, and never uses
an id again.

The tablets in the hides download `current.db` in the morning and show what has been
seen lately.

## Reviewing

Reviewers go through the entries and correct species and counts where a photo or a
second observer says otherwise. They work in `current.db`, often some weeks after the
sighting. `reviewed_at` says when an entry was last corrected; it stays empty if
nothing had to be changed. The corrected version is the one that counts.

## Archiving

`tools/archive.sh` runs every night at 2:30 and copies the sightings of the day before
from `current.db` to `archive.db`. It never changes or removes anything that is already
in the archive. The archive may be corrected by hand, as long as that is in the log.

## Reports

`tools/species-report.sh 2024` prints the birds counted per species in a year. The
annual report and all the other evaluations are made from the same two databases and
nothing else. If a sighting is in both, the version in `current.db` is taken.
