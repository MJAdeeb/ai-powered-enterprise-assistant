
import sqlite3

from config.settings import SQLITE_DB_PATH

def create_database():

    connection = sqlite3.connect(SQLITE_DB_PATH)
    cursor = connection.cursor()

    # Enable foreign key constraints
    cursor.execute("PRAGMA foreign_keys = ON")

    # Departments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS departments (
            department_id INTEGER PRIMARY KEY,
            department_name TEXT NOT NULL UNIQUE,
            location TEXT
        )
    """)

    # Employees table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS employees (
            employee_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            department_id INTEGER,
            manager_id INTEGER,
            hire_date TEXT,
            salary REAL NOT NULL,
            employment_status TEXT DEFAULT 'Active',

            FOREIGN KEY (department_id)
                REFERENCES departments(department_id),

            FOREIGN KEY (manager_id)
                REFERENCES employees(employee_id)
        )
    """)

    # Attendance table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            attendance_id INTEGER PRIMARY KEY,
            employee_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            check_in TEXT,
            check_out TEXT,
            status TEXT NOT NULL,

            FOREIGN KEY (employee_id)
                REFERENCES employees(employee_id),

            UNIQUE(employee_id, date)
        )
    """)

    # Salary history table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS salary_history (
            salary_id INTEGER PRIMARY KEY,
            employee_id INTEGER NOT NULL,
            salary REAL NOT NULL,
            effective_from TEXT NOT NULL,
            effective_to TEXT,

            FOREIGN KEY (employee_id)
                REFERENCES employees(employee_id)
        )
    """)

    connection.commit()
    connection.close()

    print("Company database created successfully!")
    print(f"Database location: {SQLITE_DB_PATH}")


if __name__ == "__main__":
    create_database()
