
import duckdb
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DUCKDB_PATH = (
    PROJECT_ROOT / "database" / "enterprise_analytics.duckdb"
)


def run_dbt_query(query, parameters=None):

    conn = duckdb.connect(str(DUCKDB_PATH), read_only=True)

    try:
        result = conn.execute(
            query, parameters or []
        ).fetchdf()

        return result.to_dict(orient="records")

    finally:
        conn.close()


def get_department_salary_analysis():

    return run_dbt_query("""
        SELECT *
        FROM department_salary_analysis
        ORDER BY average_salary DESC
    """)


def get_employee_department_summary():

    return run_dbt_query("""
        SELECT *
        FROM employee_department_summary
        ORDER BY department_name
    """)


def get_daily_attendance_summary():

    return run_dbt_query("""
        SELECT *
        FROM daily_attendance_summary
        ORDER BY attendance_date DESC
    """)

def get_total_salary_expenditure():

    result = run_dbt_query("""
        SELECT
            SUM(total_salary) AS total_salary_expenditure
        FROM department_salary_analysis
    """)

    return result[0]