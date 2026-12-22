-- One row per person, with or without a lease. A few old leases end before they
-- begin; they don't count.
SELECT 'person|name|plots|days|current';

SELECT p.person_id, p.name,
       COUNT(DISTINCT l.plot_no),
       SUM(CAST(julianday(l.to_on) - julianday(l.from_on) AS INTEGER) + 1),
       (SELECT GROUP_CONCAT(plot_no, ', ')
        FROM (SELECT DISTINCT o.plot_no
              FROM lease AS o
              WHERE o.person_id = p.person_id AND o.to_on IS NULL
              ORDER BY o.plot_no))
FROM person AS p
LEFT JOIN lease AS l
       ON l.person_id = p.person_id
      AND (l.to_on IS NULL OR l.to_on >= l.from_on)
GROUP BY p.person_id
ORDER BY p.person_id;
