import sqlite3
from config.settings import SQLITE_DB_PATH
from datetime import datetime

def get_employee_count():
    connection = sqlite3.connect(SQLITE_DB_PATH)
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM employees")
    result = cursor.fetchone()

    connection.close()

    return result[0]


def get_highest_paid_employee():
    connection = sqlite3.connect(SQLITE_DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT name, salary
        FROM employees
        ORDER BY salary DESC
        LIMIT 1
    """)

    result = cursor.fetchone()
    connection.close()

    return {
        "name": result[0],
        "salary": result[1]
    }


def get_department_salary_summary():
    connection = sqlite3.connect(SQLITE_DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            departments.department_name,
            COUNT(employees.employee_id),
            AVG(employees.salary)
        FROM employees
        INNER JOIN departments
        ON employees.department_id = departments.department_id
        GROUP BY departments.department_name
        ORDER BY AVG(employees.salary) DESC
    """)

    results = cursor.fetchall()
    connection.close()

    return [
        {
            "department": row[0],
            "employee_count": row[1],
            "average_salary": round(row[2], 2)
        }
        for row in results
    ]



def get_employee_attendance(name, date):

    # Normalize the date to YYYY-MM-DD
    try:
        date = datetime.strptime(
            date,
            "%d %B %Y"
        ).strftime("%Y-%m-%d")

    except ValueError:
        try:
            date = datetime.strptime(
                date,
                "%Y-%m-%d"
            ).strftime("%Y-%m-%d")

        except ValueError:
            return {
                "error": "Invalid date format. Use YYYY-MM-DD or DD Month YYYY."
            }

    conn = sqlite3.connect(SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT employees.name, attendance.date, attendance.status
        FROM attendance
        JOIN employees
        ON employees.employee_id = attendance.employee_id
        WHERE employees.name = ? AND attendance.date = ?
        """,
        (name, date)
    )

    result = cursor.fetchone()

    conn.close()

    return dict(result) if result else {
        "message": f"No attendance record found for {name} on {date}."
    }


def get_total_salary_expenditure():
    connection = sqlite3.connect(SQLITE_DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            SUM(total_salary) AS total_salary_expenditure
        FROM department_salary_analysis
    """)

    result = cursor.fetchone()
    connection.close()

    return result[0]


def get_employee_salary_history(name):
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
        WHERE employees.name = ?
        ORDER BY salary_history.effective_from
    """, (name,))

    results = cursor.fetchall()
    connection.close()

    return [
        {
            "name": row[0],
            "salary": row[1],
            "effective_from": row[2],
            "effective_to": row[3]
        }
        for row in results
    ]


def get_employee_current_salary(name: str):
    """Get the current salary of one exact employee."""

    connection = sqlite3.connect(SQLITE_DB_PATH)
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT name, salary
        FROM employees
        WHERE LOWER(name) = LOWER(?)
        """,
        (name.strip(),)
    )

    result = cursor.fetchone()
    connection.close()

    if not result:
        return f"No employee found with the exact name '{name}'."

    employee_name, salary = result

    return (
        f"{employee_name}'s current salary is "
       f"₹{salary:,.0f}."
    )


def get_departments_by_location(location: str):
    """Get all departments located in a specified city."""

    connection = sqlite3.connect(SQLITE_DB_PATH)
    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT department_name, location
        FROM departments
        WHERE LOWER(location) = LOWER(?)
        ORDER BY department_name
        """,
        (location.strip(),)
    )

    results = cursor.fetchall()
    connection.close()

    return [
        {
            "department": row[0],
            "location": row[1]
        }
        for row in results
    ]
