-- Water used between one reading of a meter and the next.
SELECT 'meter|label|from|to|days|litres|per_day|mark';

WITH pair AS (
    SELECT meter_id, line, read_on, value,
           LAG(read_on) OVER w AS before_on,
           LAG(value) OVER w AS before
    FROM good_reading
    WINDOW w AS (PARTITION BY meter_id ORDER BY read_on, line)
),
used AS (
    -- After its last digit a counter starts again at zero.
    SELECT pair.*, m.label,
           CAST(julianday(read_on) - julianday(before_on) AS INTEGER) AS days,
           CASE WHEN value >= before THEN value - before
                ELSE value - before + CAST('1' || substr('00000000', 1, m.digits) AS INTEGER)
           END AS litres
    FROM pair
    JOIN meter AS m ON m.meter_id = pair.meter_id
    WHERE before_on IS NOT NULL
),
daily AS (
    SELECT used.*, litres / days AS per_day
    FROM used
)
-- "!" marks more than twice the average of the three rows before.
SELECT meter_id, COALESCE(label, '#' || meter_id), before_on, read_on, days, litres, per_day,
       CASE WHEN per_day > 2 * AVG(per_day) OVER (
                    PARTITION BY meter_id ORDER BY read_on, line
                    ROWS BETWEEN 3 PRECEDING AND 1 PRECEDING)
            THEN '!' ELSE ''
       END
FROM daily
ORDER BY meter_id, read_on, line;
