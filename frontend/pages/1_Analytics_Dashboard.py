
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from database.dbt_tools import (
    get_department_salary_analysis,
    get_employee_department_summary,
    get_daily_attendance_summary,
    get_total_salary_expenditure,
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Enterprise Analytics",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# STYLING
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background: #0d111b;
    color: #e6eaf2;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.dashboard-title {
    font-size: 2rem;
    font-weight: 750;
    color: #f5f7ff;
    letter-spacing: -0.7px;
}

.dashboard-subtitle {
    color: #98a5ba;
    margin-top: 5px;
    margin-bottom: 25px;
}

div[data-testid="stMetric"] {
    background: #151e2e;
    border: 1px solid #29364c;
    border-radius: 13px;
    padding: 20px;
}

div[data-testid="stMetricLabel"] {
    color: #aab6c9;
}

div[data-testid="stMetricValue"] {
    color: #f5f7ff;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #29364c;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@st.cache_data(ttl=60)
def load_analytics():
    department_data = get_department_salary_analysis()

    employee_data = get_employee_department_summary()

    attendance_data = get_daily_attendance_summary()

    expenditure_data = get_total_salary_expenditure()

    department_df = pd.DataFrame(department_data)
    employee_df = pd.DataFrame(employee_data)

    if (
        "headcount" in employee_df.columns
        and "employee_count" not in employee_df.columns
    ):
        employee_df = employee_df.rename(
            columns={"headcount": "employee_count"}
        )

    return (
        department_df,
        employee_df,
        pd.DataFrame(attendance_data),
        expenditure_data
    )


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def format_currency(value):
    return f"₹{value:,.2f}"


def show_chart_empty_message():
    st.info("No data is currently available for this chart.")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

header_left, header_right = st.columns([4, 1])

with header_left:

    st.markdown(
        '<div class="dashboard-title">'
        '📊 Enterprise Analytics Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="dashboard-subtitle">'
        'Company workforce, salary and attendance insights '
        'powered by dbt and DuckDB.'
        '</div>',
        unsafe_allow_html=True
    )

with header_right:

    if st.button("↻ Refresh Data", use_container_width=True):
        load_analytics.clear()
        st.rerun()


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

try:

    (
        department_df,
        employee_df,
        attendance_df,
        expenditure
    ) = load_analytics()
    
except Exception as error:

    st.error("Unable to load analytics data from DuckDB.")

    with st.expander("Technical error details"):
        st.exception(error)

    st.stop()


# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

required_department_columns = {
    "department_name",
    "employee_count",
    "average_salary",
    "total_salary",
    "highest_salary",
    "lowest_salary"
}

if not required_department_columns.issubset(
    department_df.columns
):
    st.error(
        "Department analytics data is missing required columns."
    )
    st.stop()


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

total_employees = int(department_df["employee_count"].sum())

total_departments = len(department_df)

total_expenditure = float(
    expenditure["total_salary_expenditure"]
)

total_attendance = 0
total_present = 0
total_absent = 0
total_late = 0

if not attendance_df.empty:

    total_attendance = int(
        attendance_df["total_records"].sum()
    )

    total_present = int(
        attendance_df["present_count"].sum()
    )

    total_absent = int(
        attendance_df["absent_count"].sum()
    )

    total_late = int(
        attendance_df["late_count"].sum()
    )


st.markdown("### Company Overview")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)

kpi1.metric(
    "Total Employees",
    f"{total_employees:,}"
)

kpi2.metric(
    "Departments",
    f"{total_departments:,}"
)

kpi3.metric(
    "Total Salary Expenditure",
    f"₹{total_expenditure:,.0f}"
)

kpi4.metric(
    "Attendance Records",
    f"{total_attendance:,}"
)

st.caption(
    "Salary expenditure is the aggregate of the salary values "
    "stored in the company dataset. The dataset does not specify "
    "a pay period."
)

st.divider()


# --------------------------------------------------
# SALARY ANALYTICS
# --------------------------------------------------

st.markdown("### 💰 Salary Analytics")

salary_tab, expenditure_tab = st.tabs([
    "Department Salary Comparison",
    "Salary Expenditure"
])


with salary_tab:

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("#### Average Salary by Department")

        if not department_df.empty:

            average_salary_chart = (
                department_df[
                    ["department_name", "average_salary"]
                ]
                .set_index("department_name")
                .sort_values("average_salary", ascending=False)
            )

            st.bar_chart(
                average_salary_chart,
                x_label="Department",
                y_label="Average Salary (INR)"
            )

        else:
            show_chart_empty_message()

    with col2:

        st.markdown("#### Highest and Lowest Salary")

        if not department_df.empty:

            salary_range = department_df[
                [
                    "department_name",
                    "highest_salary",
                    "lowest_salary"
                ]
            ].set_index("department_name")

            st.bar_chart(
                salary_range,
                x_label="Department",
                y_label="Salary (INR)"
            )

        else:
            show_chart_empty_message()


with expenditure_tab:

    st.markdown("#### Total Salary by Department")

    if not department_df.empty:

        expenditure_chart = (
            department_df[
                ["department_name", "total_salary"]
            ]
            .set_index("department_name")
            .sort_values("total_salary", ascending=False)
        )

        st.bar_chart(
            expenditure_chart,
            x_label="Department",
            y_label="Total Salary (INR)"
        )

        highest_department = department_df.loc[
            department_df["total_salary"].idxmax()
        ]

        st.info(
            f"Highest aggregate department salary: "
            f"{highest_department['department_name']} — "
            f"{format_currency(highest_department['total_salary'])}"
        )

    else:
        show_chart_empty_message()


st.divider()


# --------------------------------------------------
# WORKFORCE ANALYTICS
# --------------------------------------------------

st.markdown("### 👥 Workforce Analytics")

workforce_col1, workforce_col2 = st.columns(2)

with workforce_col1:

    st.markdown("#### Employee Count by Department")

    if not employee_df.empty:

        if {
            "department_name",
            "employee_count"
        }.issubset(employee_df.columns):

            employee_chart = (
                employee_df[
                    ["department_name", "employee_count"]
                ]
                .set_index("department_name")
                .sort_values("employee_count", ascending=False)
            )

            st.bar_chart(
                employee_chart,
                x_label="Department",
                y_label="Employees"
            )

        else:
            st.warning(
                "Employee department data does not contain "
                "the expected columns."
            )

    else:
        show_chart_empty_message()


with workforce_col2:

    st.markdown("#### Department Locations")

    if (
        not employee_df.empty
        and "department_name" in employee_df.columns
        and "location" in employee_df.columns
    ):

        location_table = employee_df[
            ["department_name", "location", "employee_count"]
        ].copy()

        st.dataframe(
            location_table,
            use_container_width=True,
            hide_index=True
        )

    else:
        show_chart_empty_message()


st.divider()


# --------------------------------------------------
# ATTENDANCE ANALYTICS
# --------------------------------------------------

st.markdown("### 📅 Attendance Analytics")

if not attendance_df.empty:

    attendance_col1, attendance_col2 = st.columns(2)

    with attendance_col1:

        st.markdown("#### Attendance Distribution")

        attendance_totals = pd.DataFrame({
            "Status": ["Present", "Absent", "Late"],
            "Employees": [
                total_present,
                total_absent,
                total_late
            ]
        }).set_index("Status")

        st.bar_chart(
            attendance_totals,
            x_label="Attendance Status",
            y_label="Number of Records"
        )

    with attendance_col2:

        st.markdown("#### Attendance Summary")

        attendance_display = attendance_df.copy()

        attendance_display["attendance_date"] = (
            attendance_display["attendance_date"].astype(str)
        )

        st.dataframe(
            attendance_display,
            use_container_width=True,
            hide_index=True
        )

    attendance_percent = (
        total_present / total_attendance * 100
        if total_attendance else 0
    )

    st.metric(
        "Present Attendance Rate",
        f"{attendance_percent:.1f}%"
    )

else:

    st.info("No attendance data is available.")


st.divider()


# --------------------------------------------------
# DEPARTMENT PERFORMANCE TABLE
# --------------------------------------------------

st.markdown("### 📋 Department Performance Details")

if not department_df.empty:

    display_df = department_df.copy()

    currency_columns = [
        "average_salary",
        "total_salary",
        "highest_salary",
        "lowest_salary"
    ]

    for column in currency_columns:

        display_df[column] = display_df[column].apply(
            format_currency
        )

    display_df = display_df.rename(
        columns={
            "department_name": "Department",
            "employee_count": "Employees",
            "average_salary": "Average Salary",
            "total_salary": "Total Salary",
            "highest_salary": "Highest Salary",
            "lowest_salary": "Lowest Salary"
        }
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

else:

    show_chart_empty_message()


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Enterprise AI Assistant | Analytics powered by dbt + DuckDB"
)
