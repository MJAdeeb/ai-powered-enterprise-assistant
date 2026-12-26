
SELECT
    d.department_id,
    d.department_name,
    d.location,
    COUNT(e.employee_id) AS employee_count,
    ROUND(AVG(e.salary), 2) AS average_salary,
    MAX(e.salary) AS highest_salary,
    MIN(e.salary) AS lowest_salary
FROM {{ ref('stg_departments') }} d
LEFT JOIN {{ ref('stg_employees') }} e
    ON d.department_id = e.department_id
GROUP BY
    d.department_id,
    d.department_name,
    d.location
