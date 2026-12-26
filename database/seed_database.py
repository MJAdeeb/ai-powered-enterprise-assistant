
import sqlite3
from config.settings import SQLITE_DB_PATH


def seed_database():

    connection = sqlite3.connect(SQLITE_DB_PATH)
    cursor = connection.cursor()

    cursor.execute("PRAGMA foreign_keys = ON")

    # 1. Insert departments
    departments = [
        (1, "Engineering", "Bengaluru"),
        (2, "Human Resources", "Bengaluru"),
        (3, "Finance", "Mumbai"),
        (4, "Marketing", "Bengaluru"),
        (5, "Sales", "Delhi")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO departments
        (department_id, department_name, location)
        VALUES (?, ?, ?)
    """, departments)

    # 2. Insert employees
    employees = [
        (1, "Arun", "arun@company.com", 1, None, "2021-01-15", 90000, "Active"),
        (2, "Rahul", "rahul@company.com", 1, 1, "2022-03-10", 75000, "Active"),
        (3, "Priya", "priya@company.com", 1, 1, "2022-06-20", 80000, "Active"),
        (4, "Kiran", "kiran@company.com", 1, 1, "2023-02-01", 65000, "Active"),

        (5, "Sneha", "sneha@company.com", 2, None, "2020-08-12", 85000, "Active"),
        (6, "Meera", "meera@company.com", 2, 5, "2022-09-05", 60000, "Active"),
        (7, "Vikram", "vikram@company.com", 2, 5, "2023-04-18", 55000, "Active"),

        (8, "John", "john@company.com", 3, None, "2019-11-25", 95000, "Active"),
        (9, "Anita", "anita@company.com", 3, 8, "2021-07-14", 70000, "Active"),
        (10, "David", "david@company.com", 3, 8, "2023-01-09", 58000, "Active"),

        (11, "Neha", "neha@company.com", 4, None, "2020-05-11", 82000, "Active"),
        (12, "Sanjay", "sanjay@company.com", 4, 11, "2022-12-01", 62000, "Active"),

        (13, "Mohit", "mohit@company.com", 5, None, "2019-03-21", 88000, "Active"),
        (14, "Aisha", "aisha@company.com", 5, 13, "2021-10-15", 68000, "Active"),
        (15, "Imran", "imran@company.com", 5, 13, "2023-08-07", 52000, "Active")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO employees
        (employee_id, name, email, department_id, manager_id,
         hire_date, salary, employment_status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, employees)

    # 3. Insert attendance records
    attendance = [
        (1, 1, "2026-12-14", "09:00", "18:00", "Present"),
        (2, 2, "2026-12-14", "09:15", "18:00", "Present"),
        (3, 3, "2026-12-14", None, None, "Absent"),
        (4, 4, "2026-12-14", "09:05", "17:45", "Present"),
        (5, 5, "2026-12-14", "09:00", "18:00", "Present"),
        (6, 6, "2026-12-14", "09:30", "18:00", "Late"),
        (7, 7, "2026-12-14", None, None, "Absent"),
        (8, 8, "2026-12-14", "08:55", "18:00", "Present"),
        (9, 9, "2026-12-14", "09:00", "18:00", "Present"),
        (10, 10, "2026-12-14", None, None, "Absent"),
        (11, 11, "2026-12-14", "09:10", "18:00", "Present"),
        (12, 12, "2026-12-14", "09:00", "18:00", "Present"),
        (13, 13, "2026-12-14", "09:00", "18:00", "Present"),
        (14, 14, "2026-12-14", "09:20", "18:00", "Late"),
        (15, 15, "2026-12-14", None, None, "Absent")
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO attendance
        (attendance_id, employee_id, date, check_in, check_out, status)
        VALUES (?, ?, ?, ?, ?, ?)
    """, attendance)

    # 4. Insert salary history
    salary_history = [
        (1, 1, 80000, "2021-01-15", "2023-01-01"),
        (2, 1, 90000, "2023-01-02", None),

        (3, 2, 65000, "2022-03-10", "2024-01-01"),
        (4, 2, 75000, "2024-01-02", None),

        (5, 3, 70000, "2022-06-20", "2024-06-01"),
        (6, 3, 80000, "2024-06-02", None),

        (7, 8, 85000, "2019-11-25", "2023-01-01"),
        (8, 8, 95000, "2023-01-02", None)
    ]

    cursor.executemany("""
        INSERT OR IGNORE INTO salary_history
        (salary_id, employee_id, salary, effective_from, effective_to)
        VALUES (?, ?, ?, ?, ?)
    """, salary_history)

    connection.commit()
    connection.close()

    print("Company database populated successfully!")


if __name__ == "__main__":
    seed_database()
