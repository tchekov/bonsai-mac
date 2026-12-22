-- Work hours per person and year. Everybody owes six hours a year. Only whole
-- quarters of an hour count towards them.
SELECT 'year|person|name|minutes|quarters|hours|missing';

WITH work AS (
    -- The effort is a number of minutes, or of hours if it ends in "h". Cutting
    -- hedges and running the shredder ("Häckseln") count double.
    SELECT person_id,
           CAST(substr(done_on, 1, 4) AS INTEGER) AS year,
           CAST(effort AS INTEGER)
           * CASE WHEN effort LIKE '%h' THEN 60 ELSE 1 END
           * CASE WHEN task LIKE '%hedge%' OR task = 'Häckseln' COLLATE NOCASE
                  THEN 2 ELSE 1
             END AS minutes
    FROM duty
),
total AS (
    SELECT year, person_id, SUM(minutes) AS minutes, SUM(minutes) / 15 AS quarters
    FROM work
    GROUP BY year, person_id
)
SELECT t.year, t.person_id, p.name, t.minutes, t.quarters,
       ROUND(t.quarters / 4.0, 1),
       MAX(360 - t.quarters * 15, 0)
FROM total AS t
LEFT JOIN person AS p ON p.person_id = t.person_id
ORDER BY t.year, t.person_id;
