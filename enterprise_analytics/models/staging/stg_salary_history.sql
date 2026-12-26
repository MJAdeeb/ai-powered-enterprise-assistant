
SELECT
    CAST(salary_id AS INTEGER) AS salary_id,
    CAST(employee_id AS INTEGER) AS employee_id,
    CAST(salary AS DECIMAL(12, 2)) AS salary,
    CAST(effective_from AS DATE) AS effective_from,
    CAST(effective_to AS DATE) AS effective_to
FROM raw_salary_history
