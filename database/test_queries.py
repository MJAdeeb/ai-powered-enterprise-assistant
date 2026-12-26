import sqlite3
from config.settings import SQLITE_DB_PATH

connection = sqlite3.connect(SQLITE_DB_PATH)
cursor = connection.cursor()

cursor.execute("""
    SELECT
        employees.name,
        salary_history.salary,
        salary_history.effective_from,
        salary_history.effective_to
    FROM salary_history
    INNER JOIN employees
    ON salary_history.employee_id = employees.employee_id
    WHERE employees.name = 'Arun'
    ORDER BY salary_history.effective_from;
""")

results = cursor.fetchall()

for row in results:
    print(row)

employees = cursor.fetchall()

for employee in employees:
    print(employee)

connection.close()
