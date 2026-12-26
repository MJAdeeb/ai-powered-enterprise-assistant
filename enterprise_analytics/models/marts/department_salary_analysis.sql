
SELECT
    d.department_name,
    COUNT(e.employee_id) AS employee_count,
    ROUND(AVG(e.salary), 2) AS average_salary,
    SUM(e.salary) AS total_salary,
    MAX(e.salary) AS highest_salary,
    MIN(e.salary) AS lowest_salary
FROM {{ ref('stg_departments') }} d
INNER JOIN {{ ref('stg_employees') }} e
    ON d.department_id = e.department_id
GROUP BY d.department_name
ORDER BY average_salary DESC
