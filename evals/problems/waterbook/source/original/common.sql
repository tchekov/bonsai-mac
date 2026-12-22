-- Views that several reports use.

-- Readings that count: of a meter we have, and not discarded. A discarded reading
-- stays in the file with a note such as "void, misread".
CREATE VIEW good_reading AS
SELECT r.line, r.meter_id, r.read_on, r.value
FROM reading AS r
JOIN meter AS m ON m.meter_id = r.meter_id
WHERE COALESCE(r.note, '') NOT LIKE 'void%';

-- The statement of every closed year for every meter: what went through it, and
-- what went through the meters directly below it.
CREATE VIEW statement AS
SELECT y.year, m.meter_id,
       (SELECT c.litres
        FROM closed AS c
        WHERE c.year = y.year AND c.meter_id = m.meter_id) AS own,
       (SELECT SUM(c.litres)
        FROM meter AS k
        JOIN closed AS c ON c.meter_id = k.meter_id AND c.year = y.year
        WHERE k.parent_id = m.meter_id) AS below
FROM (SELECT DISTINCT year FROM closed) AS y
CROSS JOIN meter AS m;
