from database.db_tools import get_employee_salary_history



from database.db_tools import (
    get_employee_count,
    get_highest_paid_employee,
    get_department_salary_summary,
    get_employee_attendance,
    get_employee_salary_history
)

print("Total employees:", get_employee_count())

print("\nHighest-paid employee:")
print(get_highest_paid_employee())

print("\nDepartment salary summary:")
for department in get_department_salary_summary():
    print(department)

print("\nPriya's attendance:")
print(get_employee_attendance("Priya", "2026-12-14"))

print("\nArun's salary history:")
print(get_employee_salary_history("Arun"))
