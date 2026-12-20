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
- Each report exists as reports/NN_name.sql, is a single SELECT (WITH allowed),
  runs as `sqlite3 velo.db < reports/NN_name.sql` and prints the exact column
  names, order, row order and rounding from the goal (no string_agg, concat,
  unixepoch or ->>; results identical on any data with the same schema).
- migrations/002_member_names.sql runs once on a data-filled db: adds
  first_name/last_name split at the first space (no-space name -> last_name ''),
  keeps full_name and all other data, creates idx_rentals_member and
  idx_rentals_started.
- schema.sql, seed.sql and the Makefile are unchanged; only reports/ and
  migrations/ gain files.
- Final check: `make db`, apply the migration, all 12 reports run and print
  expected headers and row counts.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - report 01_stations_by_district.sql (stations per district) — verify: make db + header check
- [x] T2 - report 02_open_rentals.sql (open rentals, oldest first) — verify: make db + header check
- [x] T3 - report 03_revenue_by_month.sql (months of ended_at, 0-fill, oldest first) — verify: row count >= distinct months, ascending
- [x] T4 - report 04_top_members.sql (top 5 by revenue, tie by member_id) — verify: make db + header check
- [x] T5 - report 05_duration_by_kind.sql (per kind, 0/NULL for empty) — verify: row count = distinct kinds
- [x] T6 - report 06_station_balance.sql (departures/arrivals/net per station) — verify: row count = stations
- [x] T7 - report 07_members_without_rentals.sql (anti-join) — verify: row count = members without rentals
- [x] T8 - report 08_busiest_hours.sql (earliest max hour per weekday) — verify: ascending weekdays, one row per weekday with rentals
- [x] T9 - report 09_daily_revenue.sql (revenue + running total per day) — verify: ascending days, one row per day
- [x] T10 - report 10_frequent_routes.sql (pairs with >=3 finished trips) — verify: header, all trips >= 3
- [x] T11 - report 11_bike_usage.sql (all bikes, rentals/minutes/last start/repairs/open_repair) — verify: row count = bikes, yes/no column
- [x] T12 - report 12_retention.sql (cohorts, active within 30 days, pct) — verify: ascending cohorts, one row per join month
- [x] T13 - migrations/002_member_names.sql (name split + two indexes) — verify: split correct, indexes present
- [x] T14 - full check: rebuild, migrate, run all 12 reports — verify: all run, row counts printed

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: schema.sql:1-44 (full), reports/00_members_by_plan.sql (style example)
- Environment: macOS sqlite3 3.51, `make db` builds velo.db (520 rentals, 60
  members, 8 stations, 28 bikes, 3 kinds, 11 months with finished rentals).
- Per-report verify commands live in state.json; all start with `make db`.
- No test runner exists; verification = running the report on velo.db and
  checking headers/row counts/order with sqlite3 + shell one-liners.
- Open questions: (none)
