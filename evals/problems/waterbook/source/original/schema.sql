-- The files as they are: every field is text, an empty one is ''.
CREATE TABLE in_people   (person_id TEXT, name TEXT);
CREATE TABLE in_plots    (plot_no TEXT, section TEXT, area TEXT, meter_id TEXT);
CREATE TABLE in_leases   (person_id TEXT, plot_no TEXT, from_on TEXT, to_on TEXT);
CREATE TABLE in_meters   (meter_id TEXT, parent_id TEXT, label TEXT, digits TEXT);
CREATE TABLE in_readings (meter_id TEXT, read_on TEXT, value TEXT, note TEXT);
CREATE TABLE in_duties   (person_id TEXT, done_on TEXT, task TEXT, effort TEXT);
CREATE TABLE in_closed   (year TEXT, meter_id TEXT, litres TEXT);
CREATE TABLE in_credit   (seq TEXT, kind TEXT, person_id TEXT, other_id TEXT,
                          amount TEXT, ref TEXT);

-- The same after load.sql: numbers are numbers, an empty field is NULL. "line" is
-- the position in the file.
CREATE TABLE person (
    person_id INTEGER PRIMARY KEY,
    name      TEXT
);

CREATE TABLE meter (
    meter_id  INTEGER PRIMARY KEY,
    parent_id INTEGER,              -- the meter upstream; none for a main meter
    label     TEXT,
    digits    INTEGER               -- of the counter: 5 digits run up to 99999
);
CREATE INDEX meter_parent ON meter (parent_id);

CREATE TABLE plot (
    plot_no   TEXT PRIMARY KEY,
    section   TEXT,
    area      INTEGER,              -- square metres
    meter_id  INTEGER
);
CREATE INDEX plot_meter ON plot (meter_id);

CREATE TABLE lease (
    line      INTEGER PRIMARY KEY,
    person_id INTEGER,
    plot_no   TEXT,
    from_on   TEXT,
    to_on     TEXT                  -- the last day; none while the lease runs
);
CREATE INDEX lease_person ON lease (person_id);

CREATE TABLE reading (
    line      INTEGER PRIMARY KEY,
    meter_id  INTEGER,
    read_on   TEXT,
    value     INTEGER,              -- litres on the counter
    note      TEXT
);

CREATE TABLE duty (
    line      INTEGER PRIMARY KEY,
    person_id INTEGER,
    done_on   TEXT,
    task      TEXT,
    effort    TEXT                  -- as written on the sheet: "90 min", "2 h"
);

CREATE TABLE closed (               -- the yearly statement, once the books are closed
    year      INTEGER,
    meter_id  INTEGER,
    litres    INTEGER,
    PRIMARY KEY (year, meter_id)
);
