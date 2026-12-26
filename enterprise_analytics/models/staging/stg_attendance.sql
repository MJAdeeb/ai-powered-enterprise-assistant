
SELECT
    CAST(attendance_id AS INTEGER) AS attendance_id,
    CAST(employee_id AS INTEGER) AS employee_id,
    CAST(date AS DATE) AS attendance_date,
    check_in,
    check_out,
    status
FROM raw_attendance
