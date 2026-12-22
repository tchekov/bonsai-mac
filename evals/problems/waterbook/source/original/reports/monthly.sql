-- What each counter showed on the first of every month, estimated on a straight
-- line between two readings, and from that the use per month. The total runs
-- through the year of a section.
SELECT 'section|month|meter|counter|use|total';

WITH RECURSIVE span AS (
    SELECT meter_id,
           read_on AS from_on, value AS from_value,
           LEAD(read_on) OVER w AS to_on,
           LEAD(value) OVER w AS to_value
    FROM good_reading
    WINDOW w AS (PARTITION BY meter_id ORDER BY read_on, line)
),
month(first) AS (
    SELECT date(MIN(read_on), 'start of month') FROM good_reading
    UNION ALL
    SELECT date(first, '+1 month') FROM month
    WHERE first < (SELECT MAX(read_on) FROM good_reading)
),
-- A counter that started again at zero is put right first, as in usage.sql.
estimate AS (
    SELECT s.meter_id, m.first,
           s.from_value
           + (s.to_value - s.from_value)
             * CAST(julianday(m.first) - julianday(s.from_on) AS INTEGER)
             / CAST(julianday(s.to_on) - julianday(s.from_on) AS INTEGER) AS counter
    FROM span AS s
    JOIN month AS m ON m.first >= s.from_on AND m.first < s.to_on
    UNION ALL
    SELECT meter_id, from_on, from_value
    FROM span
    WHERE to_on IS NULL AND substr(from_on, 9) = '01'
),
monthly AS (
    SELECT e.*,
           (SELECT MIN(p.section) FROM plot AS p WHERE p.meter_id = e.meter_id) AS section,
           LEAD(counter) OVER (PARTITION BY meter_id ORDER BY first) - counter AS used
    FROM estimate AS e
)
SELECT section, substr(first, 1, 7), meter_id, counter, used,
       SUM(used) OVER (PARTITION BY section, substr(first, 1, 4) ORDER BY first)
FROM monthly
ORDER BY section, first, meter_id;
