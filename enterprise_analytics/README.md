
# Enterprise Analytics

This dbt project transforms synthetic company data stored in DuckDB into
analytics-ready datasets.

## Data Sources

The following raw tables are loaded from the SQLite company database:

- raw_departments
- raw_employees
- raw_attendance
- raw_salary_history

## Data Models

### Staging

Staging models prepare and standardise the raw company data.

### Marts

The analytics layer contains:

- daily_attendance_summary
- department_salary_analysis
- employee_department_summary

## Configuration

Configure the dbt profile named `enterprise_analytics`
in your user-level `.dbt/profiles.yml` file.

Refer to `profiles.yml.example` for the configuration structure.

## Running the Project

```bash
dbt debug
dbt run
dbt test
```

The resulting models are materialised in DuckDB.
