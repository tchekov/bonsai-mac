.mode tabs
.import --skip 1 people.tsv in_people
.import --skip 1 plots.tsv in_plots
.import --skip 1 leases.tsv in_leases
.import --skip 1 meters.tsv in_meters
.import --skip 1 readings.tsv in_readings
.import --skip 1 duties.tsv in_duties
.import --skip 1 closed.tsv in_closed
.import --skip 1 credit.tsv in_credit

INSERT INTO person
SELECT CAST(person_id AS INTEGER), NULLIF(name, '')
FROM in_people;

INSERT INTO meter
SELECT CAST(meter_id AS INTEGER), CAST(NULLIF(parent_id, '') AS INTEGER),
       NULLIF(label, ''), CAST(NULLIF(digits, '') AS INTEGER)
FROM in_meters;

-- Sections were typed by hand for years, some with blanks around them.
INSERT INTO plot
SELECT plot_no, NULLIF(TRIM(section), ''),
       CAST(NULLIF(area, '') AS INTEGER), CAST(NULLIF(meter_id, '') AS INTEGER)
FROM in_plots;

INSERT INTO lease
SELECT rowid, CAST(person_id AS INTEGER), plot_no, from_on, NULLIF(to_on, '')
FROM in_leases;

INSERT INTO reading
SELECT rowid, CAST(meter_id AS INTEGER), read_on, CAST(value AS INTEGER), NULLIF(note, '')
FROM in_readings;

INSERT INTO duty
SELECT rowid, CAST(person_id AS INTEGER), done_on, NULLIF(task, ''), NULLIF(effort, '')
FROM in_duties;

INSERT INTO closed
SELECT CAST(year AS INTEGER), CAST(meter_id AS INTEGER), CAST(NULLIF(litres, '') AS INTEGER)
FROM in_closed;

-- Every report prints its own header line, so that it is there without rows too.
.headers off
.mode list
.separator "|"
