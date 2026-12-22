-- The loss of a branch is paid for by the people whose plots hang on it, in
-- proportion to area and leased days. Whole litres only: what is left over goes
-- one litre each to the largest remainders.
SELECT 'year|branch|plot|person|from|days|litres';

WITH held AS (
    SELECT s.year, s.meter_id AS branch, s.own - s.below AS loss,
           p.plot_no, p.area, l.person_id, l.from_on, l.line,
           CAST(julianday(MIN(COALESCE(l.to_on, '9999-12-31'), s.year || '-12-31'))
                - julianday(MAX(l.from_on, s.year || '-01-01')) AS INTEGER) + 1 AS days
    FROM statement AS s
    JOIN meter AS m ON m.parent_id = s.meter_id
    JOIN plot AS p ON p.meter_id = m.meter_id
    JOIN lease AS l ON l.plot_no = p.plot_no
    WHERE s.own - s.below IS NOT NULL
),
weighed AS (
    SELECT held.*, area * days AS weight,
           SUM(area * days) OVER (PARTITION BY year, branch) AS total
    FROM held
    WHERE days > 0 AND area > 0
),
divided AS (
    SELECT weighed.*, loss * weight / total AS litres, loss * weight % total AS rest
    FROM weighed
),
placed AS (
    SELECT divided.*,
           loss - SUM(litres) OVER (PARTITION BY year, branch) AS left_over,
           ROW_NUMBER() OVER (PARTITION BY year, branch
                              ORDER BY ABS(rest) DESC, plot_no, from_on, line) AS nr
    FROM divided
)
SELECT year, branch, plot_no, person_id, from_on, days,
       litres + CASE WHEN nr > ABS(left_over) THEN 0
                     WHEN left_over < 0 THEN -1
                     ELSE 1
                END
FROM placed
ORDER BY year, branch, plot_no, from_on, line;
