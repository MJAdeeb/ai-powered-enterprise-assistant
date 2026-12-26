
from mcp.server.mcpserver import MCPServer

from database.db_tools import (
    get_employee_count,
    get_highest_paid_employee,
    get_department_salary_summary,
    get_employee_attendance,
    get_employee_salary_history,
    get_employee_current_salary,
    get_departments_by_location
)

from database.dbt_tools import (
    get_department_salary_analysis,
    get_employee_department_summary,
    get_daily_attendance_summary,
    get_total_salary_expenditure
)
# Create the MCP server
mcp = MCPServer("Company Database Server")


@mcp.tool()
def employee_count():
    """Get the total number of employees in the company."""
    return get_employee_count()


@mcp.tool()
def highest_paid_employee():
    """Get the name and salary of the highest-paid employee."""
    return get_highest_paid_employee()


@mcp.tool()
def department_salary_summary():
    """Get employee counts and average salaries for all departments."""
    return get_department_salary_summary()


@mcp.tool()
def employee_attendance(name: str, date: str):
    """Get an employee's attendance status for a specific date."""
    return get_employee_attendance(name, date)


@mcp.tool()
def employee_salary_history(name: str):
    """Get the salary history of a specific employee."""
    return get_employee_salary_history(name)

@mcp.tool()
def department_salary_analysis():
    """Get average salary, total salary and employee counts by department."""
    return get_department_salary_analysis()


@mcp.tool()
def employee_department_summary():
    """Get employee counts and salary statistics for each department."""
    return get_employee_department_summary()


@mcp.tool()
def daily_attendance_summary():
    """Get daily company attendance totals, including present, absent and late employees."""
    return get_daily_attendance_summary()

@mcp.tool()
def total_salary_expenditure():
    """Get the total salary expenditure across all company departments."""
    return get_total_salary_expenditure()


@mcp.tool()
def current_employee_salary(name: str):
    """Get the current salary of a specific employee by exact name."""
    return get_employee_current_salary(name)


@mcp.tool()
def departments_by_location(location: str):
    """Find all company departments located in a specific city."""
    return get_departments_by_location(location)

if __name__ == "__main__":
    mcp.run(transport="stdio")
