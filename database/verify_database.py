import sqlite3
from config.settings import SQLITE_DB_PATH

def verify_database():
    connection = sqlite3.connect(SQLITE_DB_PATH)
    cursor = connection.cursor()

    tables = [
        "departments",
        "employees",
        "attendance",
        "salary_history"
    ]

    print("DATABASE VERIFICATION")
    print("---------------------")

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"{table}: {count} records")

    connection.close()

if __name__ == "__main__":
    verify_database()