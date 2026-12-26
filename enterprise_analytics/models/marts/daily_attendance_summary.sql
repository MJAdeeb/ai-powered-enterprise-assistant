
SELECT
    a.attendance_date,
    COUNT(*) AS total_records,
    SUM(CASE WHEN LOWER(a.status) = 'present' THEN 1 ELSE 0 END)
        AS present_count,
    SUM(CASE WHEN LOWER(a.status) = 'absent' THEN 1 ELSE 0 END)
        AS absent_count,
    SUM(CASE WHEN LOWER(a.status) = 'late' THEN 1 ELSE 0 END)
        AS late_count
FROM {{ ref('stg_attendance') }} a
GROUP BY a.attendance_date
ORDER BY a.attendance_date
