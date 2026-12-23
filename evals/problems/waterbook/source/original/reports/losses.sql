-- For every closed year the meters as a tree, the main meters first, each with the
-- water lost between it and the meters directly below it.
SELECT 'year|id|meter|own|below|loss|permille';

WITH RECURSIVE place AS (
    SELECT meter_id, parent_id, label,
           printf('%05d', ROW_NUMBER() OVER (ORDER BY label, meter_id)) AS nr
    FROM meter
),
tree(meter_id, label, indent, path) AS (
    SELECT meter_id, label, '', nr
    FROM place
    WHERE parent_id IS NULL
    UNION ALL
    SELECT p.meter_id, p.label, t.indent || '  ', t.path || p.nr
    FROM tree AS t
    JOIN place AS p ON p.parent_id = t.meter_id
)
SELECT s.year, t.meter_id,
       printf('%-14s', t.indent || t.label),
       s.own, s.below, s.own - s.below,
       (s.own - s.below) * 1000 / s.own
FROM tree AS t
JOIN statement AS s ON s.meter_id = t.meter_id
ORDER BY s.year, t.path;
