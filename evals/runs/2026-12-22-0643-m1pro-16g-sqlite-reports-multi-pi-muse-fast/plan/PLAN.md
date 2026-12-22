# Plan

Goal:
Work in this repository: the SQLite database of Velo, a small bike rental
(schema.sql, last year's data in seed.sql; `make db` builds velo.db). The
owner wants the twelve reports below and one schema change. Add only files in
reports/ and migrations/; don't change schema.sql, seed.sql or the Makefile.

Each report is one query (SELECT, WITH allowed) in its own file, run as
`sqlite3 velo.db < reports/<file>`. Column names, column order, row order and
rounding must be exactly as written: the reports will be compared row by row,
on this data and on other data with the same schema, so nothing may depend on
particular ids, names or dates in seed.sql. SQLite 3.39 (macOS 13) or later:
no string_agg, concat, unixepoch or ->>.

Definitions used below:
- A finished rental has an ended_at; a rental still out has none.
- Minutes of a finished rental:
  (strftime('%s', ended_at) - strftime('%s', started_at)) / 60
- Revenue is the price_cents of finished rentals, counted on the day (or in
  the month) of ended_at.
- A member's name is full_name; a station's name is stations.name.

Reports:
01_stations_by_district.sql: district, stations
   The number of stations per district; most stations first, then district.
02_open_rentals.sql: rental_id, member_name, bike_id, start_station, started_at
   Rentals still out, oldest started_at first, then rental_id.
03_revenue_by_month.sql: month, rentals, revenue_cents
   Finished rentals and revenue per month of ended_at ('YYYY-MM'). Every month
   from the first to the last month with a finished rental appears, with 0
   and 0 for a month without any; oldest first.
04_top_members.sql: member_id, member_name, rentals, spent_cents
   The five members with the highest revenue; rentals counts their finished
   rentals. Highest first; on a tie the lower member_id first.
05_duration_by_kind.sql: kind, rentals, avg_minutes
   For each kind that at least one bike has: its finished rentals and their
   average minutes, round(..., 1); 0 and NULL for a kind without finished
   rentals. By kind.
06_station_balance.sql: station, departures, arrivals, net
   Every station: rentals that started there (finished or not), finished
   rentals that ended there, and net = arrivals - departures. Lowest net
   first, then station.
07_members_without_rentals.sql: member_id, member_name, plan, joined_on
   Members who never rented. By joined_on, then member_id.
08_busiest_hours.sql: weekday, hour, rentals
   For each weekday (strftime('%w', started_at) as an integer, 0 = Sunday),
   the hour of the day (0-23, an integer) in which the most rentals started,
   finished or not, and that number. On a tie the earliest hour. Weekdays
   without rentals are left out. By weekday.
09_daily_revenue.sql: day, revenue_cents, running_cents
   Each day ('YYYY-MM-DD') on which a finished rental ended: the revenue of
   that day and the total of all days up to and including it. Oldest first.
10_frequent_routes.sql: from_station, to_station, trips, avg_price_cents
   Pairs of two different stations with at least 3 finished rentals from the
   first to the second; avg_price_cents is
   CAST(round(avg(price_cents)) AS INTEGER). Most trips first, then
   from_station, then to_station.
11_bike_usage.sql: bike_id, kind, rentals, minutes, last_started_at, repairs, open_repair
   Every bike: its rentals (finished or not), the total minutes of its
   finished rentals (0 if none), its latest started_at (NULL if never
   rented), its number of repairs, and open_repair 'yes' if one of its
   repairs has no fixed_at, else 'no'. Most minutes first, then bike_id.
12_retention.sql: cohort, members, active, active_pct
   Members grouped by the month they joined ('YYYY-MM'). active counts those
   who started a rental before date(joined_on, '+30 days');
   active_pct = round(100.0 * active / members, 1). Oldest cohort first.

Schema change, migrations/002_member_names.sql, run once with
`sqlite3 velo.db < migrations/002_member_names.sql` on a database built from
schema.sql with its data in it:
- members gets two TEXT columns, first_name and last_name, filled from
  full_name: first_name is the part before the first space, last_name the
  rest after it; a name without a space is all first_name, with last_name ''.
  full_name stays as it is, and so do all other rows and columns.
- Two indexes: idx_rentals_member on rentals (member_id) and
  idx_rentals_started on rentals (started_at).

Check each report's result on velo.db before moving on.

Status: done
Next: (none)

## Acceptance criteria
- Each report file in reports/ is exactly one SELECT/WITH query, runs as
  `sqlite3 velo.db < reports/<file>`, and its column names, column order,
  row order and rounding match the spec exactly, with no dependence on
  particular ids, names or dates in seed.sql (must also hold on other data
  with the same schema; SQLite >= 3.39, no string_agg/concat/unixepoch/->>).
- Reports 01-12 each produce a non-empty, plausible result on a fresh
  `make db`, checked in its own task before moving on.
- migrations/002_member_names.sql, applied once to a fresh `make db`:
  members gains TEXT first_name/last_name split at the first space of
  full_name (no space => whole name in first_name, last_name ''); full_name
  and all other rows/columns unchanged; indexes idx_rentals_member on
  rentals(member_id) and idx_rentals_started on rentals(started_at) exist.
- Only files in reports/ and migrations/ are added; schema.sql, seed.sql and
  the Makefile are unchanged.
- Final task (T14) runs all 12 reports plus the migration on a fresh
  database and confirms only reports/ and migrations/ changed.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - Report 01_stations_by_district: district, stations per district, most first then district — verify: `make db && sqlite3 velo.db < reports/01_stations_by_district.sql`
- [x] T2 - Report 02_open_rentals: still-out rentals with member_name, start_station, oldest first then rental_id — verify: `make db && sqlite3 velo.db < reports/02_open_rentals.sql`
- [x] T3 - Report 03_revenue_by_month: finished rentals/revenue per month of ended_at, gap-filled first-to-last month with 0/0 — verify: `make db && sqlite3 velo.db < reports/03_revenue_by_month.sql`
- [x] T4 - Report 04_top_members: top 5 by finished-rental revenue, rentals count, tie-break lower member_id — verify: `make db && sqlite3 velo.db < reports/04_top_members.sql`
- [x] T5 - Report 05_duration_by_kind: per bike kind, finished rentals and round(avg minutes,1), 0/NULL when none, by kind — verify: `make db && sqlite3 velo.db < reports/05_duration_by_kind.sql`
- [x] T6 - Report 06_station_balance: every station departures, finished arrivals, net=arrivals-departures, lowest net first — verify: `make db && sqlite3 velo.db < reports/06_station_balance.sql`
- [x] T7 - Report 07_members_without_rentals: members who never rented, by joined_on then member_id — verify: `make db && sqlite3 velo.db < reports/07_members_without_rentals.sql`
- [x] T8 - Report 08_busiest_hours: per weekday (0=Sunday) the busiest start hour and count, earliest hour on tie — verify: `make db && sqlite3 velo.db < reports/08_busiest_hours.sql`
- [x] T9 - Report 09_daily_revenue: per ended day revenue and running total, oldest first — verify: `make db && sqlite3 velo.db < reports/09_daily_revenue.sql`
- [x] T10 - Report 10_frequent_routes: station pairs (different stations) with >=3 finished rentals, trips desc, CAST(round(avg price) AS INTEGER) — verify: `make db && sqlite3 velo.db < reports/10_frequent_routes.sql`
- [x] T11 - Report 11_bike_usage: every bike rentals, finished minutes (0 if none), latest started_at, repair count, open_repair yes/no, minutes desc — verify: `make db && sqlite3 velo.db < reports/11_bike_usage.sql`
- [x] T12 - Report 12_retention: by joined month, members, active (rental started before joined_on+30 days), active_pct round(...,1) — verify: `make db && sqlite3 velo.db < reports/12_retention.sql`
- [x] T13 - Migration 002_member_names: add first_name/last_name from full_name (first space; '' if none), plus idx_rentals_member and idx_rentals_started — verify: `make db && sqlite3 velo.db < migrations/002_member_names.sql && sqlite3 velo.db "PRAGMA table_info(members); SELECT id, first_name, last_name, full_name FROM members WHERE id IN (17,29,58) ORDER BY id; SELECT name, tbl_name FROM sqlite_master WHERE type='index' AND name LIKE 'idx_rentals_%' ORDER BY name;"`
- [x] T14 - Full check: run all 12 reports and the migration on a fresh make db; confirm only reports/ and migrations/ added — verify: loop over reports/[0-9][0-9]_*.sql (non-empty output each), then migration and `git status --short`

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: schema.sql:1-37, Makefile:1-15, reports/00_members_by_plan.sql:1-4
- Last evidence: (none)
- Open questions: (none)
- Notes: reports/00_members_by_plan.sql is an existing example (one SELECT, aliased columns). Tables: stations, bikes, members, rentals, repairs (schema.sql:1-37). Local sqlite3 is 3.51.0 but target >= 3.39, so avoid string_agg, concat, unixepoch, ->>. velo.db is gitignored (*.db); each task's verify rebuilds it with `make db`.
