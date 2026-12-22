-- One row per plot, by section.
SELECT 'plot|section|area|size|meter';

SELECT p.plot_no, p.section, p.area,
       CASE WHEN p.area < 200 THEN 'small'
            WHEN p.area < 400 THEN 'medium'
            ELSE 'large'
       END,
       CASE WHEN m.meter_id IS NOT NULL THEN COALESCE(m.label, '#' || m.meter_id) END
FROM plot AS p
LEFT JOIN meter AS m ON m.meter_id = p.meter_id
ORDER BY p.section COLLATE NOCASE, p.plot_no;
