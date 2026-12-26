
SELECT
    CAST(employee_id AS INTEGER) AS employee_id,
    name,
    email,
    CAST(department_id AS INTEGER) AS department_id,
    CAST(manager_id AS INTEGER) AS manager_id,
    CAST(hire_date AS DATE) AS hire_date,
    CAST(salary AS DECIMAL(12, 2)) AS salary,
    employment_status
FROM raw_employees
