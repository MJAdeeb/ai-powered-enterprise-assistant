
import sqlite3
import duckdb

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SQLITE_PATH = PROJECT_ROOT / "database" / "company.db"

DUCKDB_PATH = (
    PROJECT_ROOT / "database" / "enterprise_analytics.duckdb"
)

TABLES = [
    "departments",
    "employees",
    "attendance",
    "salary_history"
]


def load_company_data():

    sqlite_conn = sqlite3.connect(SQLITE_PATH)
    sqlite_conn.row_factory = sqlite3.Row

    duck_conn = duckdb.connect(str(DUCKDB_PATH))

    try:

        for table in TABLES:

            rows = sqlite_conn.execute(
                f"SELECT * FROM {table}"
            ).fetchall()

            columns = [
                description[0]
                for description in sqlite_conn.execute(
                    f"SELECT * FROM {table} LIMIT 0"
                ).description
            ]

            duck_conn.execute(
                f"DROP TABLE IF EXISTS raw_{table}"
            )

            column_definitions = ", ".join(
                f'"{column}" VARCHAR'
                for column in columns
            )

            duck_conn.execute(
                f"CREATE TABLE raw_{table} "
                f"({column_definitions})"
            )

            if rows:

                placeholders = ", ".join(
                    ["?" for _ in columns]
                )

                insert_sql = (
                    f"INSERT INTO raw_{table} "
                    f"VALUES ({placeholders})"
                )

                duck_conn.executemany(
                    insert_sql,
                    [tuple(row) for row in rows]
                )

            print(
                f"Loaded raw_{table}: {len(rows)} records"
            )

    finally:
        sqlite_conn.close()
        duck_conn.close()


if __name__ == "__main__":
    load_company_data()
