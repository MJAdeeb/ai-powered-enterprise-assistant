
import asyncio
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.assistant import answer_question

from database.dbt_tools import (
    get_department_salary_analysis,
    get_employee_department_summary,
    get_daily_attendance_summary,
    get_total_salary_expenditure,
)

st.set_page_config(
    page_title="Enterprise AI Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

/* Main application background */

.stApp {
    background: #0d111b;
    color: #e6eaf2;
}

/* Hide Streamlit's default header and footer */

header[data-testid="stHeader"] {
    background: transparent;
}

footer {
    visibility: hidden;
}

/* Main content width */

.block-container {
    max-width: 1050px;
    padding-top: 2rem;
    padding-bottom: 7rem;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #273247;
}

section[data-testid="stSidebar"] > div {
    padding-top: 2rem;
}

.sidebar-brand {
    font-size: 1.35rem;
    font-weight: 750;
    letter-spacing: -0.5px;
    color: #f5f7ff;
    margin-bottom: 4px;
}

.sidebar-caption {
    color: #8995aa;
    font-size: 0.82rem;
    margin-bottom: 28px;
}

.sidebar-section {
    color: #8995aa;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 1.2px;
    margin: 22px 0 12px 0;
}

/* Sidebar buttons */

section[data-testid="stSidebar"] .stButton button {
    background: #192337;
    color: #dce5f5;
    border: 1px solid #28364d;
    border-radius: 9px;
    text-align: left;
    justify-content: flex-start;
    min-height: 43px;
    transition: all 0.2s ease;
}

section[data-testid="stSidebar"] .stButton button:hover {
    background: #243653;
    border-color: #647fba;
    color: white;
}

/* Main heading */

.main-heading {
    font-size: 2rem;
    font-weight: 750;
    letter-spacing: -0.8px;
    color: #f5f7ff;
    margin-bottom: 4px;
}

.main-subheading {
    color: #98a5ba;
    font-size: 0.95rem;
    margin-bottom: 22px;
}

/* Header status */

.header-status {
    display: inline-block;
    padding: 6px 11px;
    border-radius: 20px;
    background: #172d2a;
    border: 1px solid #24594a;
    color: #6ee7b7;
    font-size: 0.75rem;
    font-weight: 600;
}

/* Welcome screen */

.welcome-container {
    padding: 45px 10px 25px 10px;
    text-align: center;
}

.welcome-icon {
    font-size: 2.7rem;
    margin-bottom: 10px;
}

.welcome-title {
    font-size: 2.1rem;
    font-weight: 750;
    letter-spacing: -1px;
    color: #f5f7ff;
}

.welcome-description {
    color: #98a5ba;
    font-size: 1rem;
    max-width: 590px;
    margin: 10px auto 25px auto;
    line-height: 1.7;
}

/* Suggestion buttons */

div[data-testid="stHorizontalBlock"] .stButton button {
    border-radius: 12px;
}

/* Chat messages */

div[data-testid="stChatMessage"] {
    background: #151e2e;
    border: 1px solid #26344b;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 14px;
}

div[data-testid="stChatMessage"]:has(
    div[data-testid="chatAvatarIcon-user"]
) {
    background: #19243a;
    border-color: #344968;
}

/* Chat text */

div[data-testid="stChatMessage"] p {
    line-height: 1.75;
    color: #e3e9f4;
}

/* Chat input */

div[data-testid="stChatInput"] {
    background: #151e2e;
    border: 1px solid #34435c;
    border-radius: 15px;
}

div[data-testid="stChatInput"] textarea {
    color: #f5f7ff;
}

/* Buttons */

.stButton button[kind="primary"] {
    background: linear-gradient(110deg, #5368d9, #7657cf);
    border: none;
    color: white;
    border-radius: 10px;
    font-weight: 600;
}

.stButton button[kind="primary"]:hover {
    border: none;
    filter: brightness(1.12);
}

/* Dividers */

hr {
    border-color: #293449;
}

/* Captions */

.stCaption {
    color: #8995aa;
}

/* Tables */

div[data-testid="stTable"] {
    border: 1px solid #293449;
    border-radius: 10px;
    overflow: hidden;
}



</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# ANALYTICS VISUALIZATION HELPERS
# --------------------------------------------------
def format_indian_currency(value):
    value = float(value)
    formatted = f"{value:,.2f}"

    integer_part, decimal_part = formatted.split(".")

    if len(integer_part) > 3:
        last_three = integer_part[-3:]
        remaining = integer_part[:-3]

        groups = []
        while len(remaining) > 2:
            groups.insert(0, remaining[-2:])
            remaining = remaining[:-2]

        if remaining:
            groups.insert(0, remaining)

        integer_part = ",".join(groups) + "," + last_three

    return f"₹{integer_part}.{decimal_part}"

def detect_visualization(question: str):
    """
    Detect whether a question should display an analytics chart.
    Uses simple rules instead of another LLM call.
    """

    q = question.lower()

    # Attendance summary
    if (
        "attendance summary" in q
        or "attendance distribution" in q
        or "attendance statistics" in q
    ):
        return "attendance"

    # Total salary expenditure and department salary distribution
    if (
        "salary expenditure" in q
        or "total payroll" in q
        or "salary by department" in q
        or "total salary by department" in q
        or "salary distribution" in q
        or "salary distribution across departments" in q
        or "salary distribution across all departments" in q
    ):
        return "expenditure"

    # Department average salary
    if (
        "average salary" in q
        or "highest average salary" in q
        or "department salary comparison" in q
    ):
        return "average_salary"

    # Employee count
    if (
        "employee count by department" in q
        or "employees in each department" in q
        or "headcount by department" in q
    ):
        return "employee_count"

    return None


def get_visualization_data(chart_type: str):
    """
    Retrieve chart data from existing dbt/DuckDB tools.
    """

    if chart_type in ("average_salary", "expenditure"):
        data = get_department_salary_analysis()

        df = pd.DataFrame(data)

        if chart_type == "average_salary":
            return {
                "title": "Average Salary by Department",
                "data": df[
                    ["department_name", "average_salary"]
                ].to_dict("records")
            }

        total = get_total_salary_expenditure()

        return {
            "title": "Total Salary by Department",
            "data": df[
                ["department_name", "total_salary"]
            ].to_dict("records"),
            "total_expenditure": total["total_salary_expenditure"]
        }

    elif chart_type == "attendance":

        data = get_daily_attendance_summary()

        return {
            "title": "Attendance Distribution",
            "data": pd.DataFrame(data).to_dict("records")
        }

    elif chart_type == "employee_count":

        data = get_employee_department_summary()

        return {
            "title": "Employees by Department",
            "data": pd.DataFrame(data).to_dict("records")
        }

    return None


def render_visualization(visualization):
    """
    Display the relevant chart below an assistant response.
    """

    if not visualization:
        return

    chart_type = visualization["type"]
    data = visualization["data"]

    st.divider()

    if chart_type == "average_salary":

        st.markdown("#### 📊 Average Salary by Department")

        df = pd.DataFrame(data)

        chart_df = df.set_index("department_name")

        st.bar_chart(
            chart_df,
            y="average_salary",
            x_label="Department",
            y_label="Average Salary (INR)"
        )

        display_df = df.copy()

        display_df["average_salary"] = (
            display_df["average_salary"].apply(
                format_indian_currency
            )
        )

        display_df = display_df.rename(columns={
            "department_name": "Department",
            "average_salary": "Average Salary"
        })

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

    elif chart_type == "expenditure":

        st.markdown("#### 💰 Department Salary Expenditure")

        df = pd.DataFrame(data)

        st.metric(
            "Total Salary Expenditure",
            f"₹{visualization['total_expenditure']:,.0f}"
        )

        chart_df = df.set_index("department_name")

        st.bar_chart(
            chart_df,
            y="total_salary",
            x_label="Department",
            y_label="Total Salary (INR)"
        )

    elif chart_type == "attendance":

        st.markdown("#### 📅 Attendance Distribution")

        df = pd.DataFrame(data)

        totals = {
            "Present": int(df["present_count"].sum()),
            "Absent": int(df["absent_count"].sum()),
            "Late": int(df["late_count"].sum())
        }

        chart_df = pd.DataFrame({
            "Status": list(totals.keys()),
            "Records": list(totals.values())
        }).set_index("Status")

        st.bar_chart(
            chart_df,
            y="Records",
            x_label="Attendance Status",
            y_label="Number of Records"
        )

        display_df = df.copy()

        display_df["attendance_date"] = (
            pd.to_datetime(
                display_df["attendance_date"]
            ).dt.strftime("%d %B %Y")
        )

        display_df = display_df.rename(columns={
            "attendance_date": "Attendance Date",
            "total_records": "Total Records",
            "present_count": "Present",
            "absent_count": "Absent",
            "late_count": "Late"
        })

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

    elif chart_type == "employee_count":

        st.markdown("#### 👥 Employees by Department")

        df = pd.DataFrame(data)

        if "headcount" in df.columns and "employee_count" not in df.columns:
            df = df.rename(
                columns={"headcount": "employee_count"}
            )

        chart_df = df.set_index("department_name")

        st.bar_chart(
            chart_df,
            y="employee_count",
            x_label="Department",
            y_label="Employees"
        )

        display_df = df[
            ["department_name", "location", "employee_count"]
        ].copy()

        display_df = display_df.rename(columns={
            "department_name": "Department",
            "location": "Location",
            "employee_count": "Employees"
        })

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown(
        '<div class="sidebar-brand">✦ Enterprise AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="sidebar-caption">'
        'Knowledge and Data Assistant'
        '</div>',
        unsafe_allow_html=True
    )

    if st.button(
        "＋   New Conversation",
        use_container_width=True,
        type="primary"
    ):
        st.session_state.messages = []
        st.session_state.pending_question = None
        st.rerun()

    st.markdown(
        '<div class="sidebar-section">AI CAPABILITIES</div>',
        unsafe_allow_html=True
    )

    modules = [
        ("📚", "RAG Document Search"),
        ("👥", "SQLite Employee Database"),
        ("📊", "dbt + DuckDB Analytics"),
        ("🔌", "MCP Tool Integration"),
        ("🧠", "LLM Orchestration"),
    ]

    for icon, module in modules:
        st.button(
            f"{icon}   {module}",
            key=f"module_{module}",
            disabled=True,
            use_container_width=True
        )

    st.divider()

    st.markdown(
        '<div class="sidebar-section">CONVERSATION</div>',
        unsafe_allow_html=True
    )

    st.caption(
        f"{len(st.session_state.messages) // 2} messages exchanged"
    )

    if st.button("🗑️   Clear Conversation", use_container_width=True):
        st.session_state.messages = []
        st.session_state.pending_question = None
        st.rerun()

    st.divider()

    st.markdown(
        """
        <div style="color:#8995aa; font-size:0.78rem; line-height:1.7;">
            <b style="color:#cbd5e1;">Powered by</b><br>
            Python · Ollama · ChromaDB<br>
            MCP · SQLite · dbt · DuckDB
        </div>
        """,
        unsafe_allow_html=True
    )


# --------------------------------------------------
# MAIN HEADER
# --------------------------------------------------

header_left, header_right = st.columns([4, 1])

with header_left:
    st.markdown(
        '<div class="main-heading">Enterprise AI Assistant</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="main-subheading">'
        'Your intelligent workspace for company knowledge and business data.'
        '</div>',
        unsafe_allow_html=True
    )

with header_right:
    st.markdown(
        '<div style="text-align:right; padding-top:12px;">'
        '<span class="header-status">● AI Workspace</span>'
        '</div>',
        unsafe_allow_html=True
    )

st.divider()


# --------------------------------------------------
# WELCOME SCREEN
# --------------------------------------------------

if not st.session_state.messages:

    st.markdown(
        """
        <div class="welcome-container">
            <div class="welcome-icon">✦</div>
            <div class="welcome-title">How can I help you today?</div>
            <div class="welcome-description">
                Ask questions about company policies, employee records,
                attendance and business analytics. Your assistant will
                retrieve the relevant information and provide an answer.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown("#### Explore what your assistant can do")

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "📚  Company policies\n\nFind answers from the employee handbook.",
            key="suggest_policy",
            use_container_width=True
        ):
            st.session_state.pending_question = (
                "What is the company's attendance policy?"
            )

        if st.button(
            "👥  Employee information\n\nFind employee and salary records.",
            key="suggest_employee",
            use_container_width=True
        ):
            st.session_state.pending_question = (
                "Who is the highest-paid employee?"
            )

    with col2:
        if st.button(
            "📊  Business analytics\n\nExplore department salary statistics.",
            key="suggest_analytics",
            use_container_width=True
        ):
            st.session_state.pending_question = (
                "Which department has the highest average salary?"
            )

        if st.button(
            "🔍  Combined questions\n\nConnect policies with employee records.",
            key="suggest_combined",
            use_container_width=True
        ):
            st.session_state.pending_question = (
                "What is the attendance policy, and was John present "
                "on 14 December 2026?"
            )


# --------------------------------------------------
# DISPLAY CHAT HISTORY
# --------------------------------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if message["role"] == "assistant":
            render_visualization(
                message.get("visualization")
            )



# --------------------------------------------------
# CHAT INPUT
# --------------------------------------------------

user_input = st.chat_input(
    "Ask about company policies, employees or analytics..."
)

# Queue typed questions for processing on the next rerun
if user_input:
    st.session_state.pending_question = user_input
    st.rerun()


# --------------------------------------------------
# PROCESS PENDING QUESTION
# --------------------------------------------------

if st.session_state.pending_question:

    question = st.session_state.pending_question
    st.session_state.pending_question = None

    # Save the user message first
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    # Display the new user message
    with st.chat_message("user"):
        st.markdown(question)

    # Generate the assistant response
    with st.chat_message("assistant"):

        with st.spinner("Searching company knowledge and data..."):

            try:
                answer = asyncio.run(answer_question(question))

                if not answer:
                    answer = (
                        "I couldn't generate an answer. "
                        "Please try again."
                    )

                visualization = None

                # Detect whether the question needs a chart
                chart_type = detect_visualization(question)

                if chart_type:

                    try:
                        chart_data = get_visualization_data(chart_type)

                        if chart_data:
                            visualization = {
                                "type": chart_type,
                                **chart_data
                            }

                    except Exception as chart_error:

                        st.warning(
                            "The answer was generated, but the "
                            "analytics chart could not be loaded."
                        )

                        with st.expander("Chart error details"):
                            st.exception(chart_error)

                # Display the answer
                st.markdown(answer)

                # Display chart if available
                if visualization:
                    render_visualization(visualization)

                # Save the complete assistant response
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "visualization": visualization
                })

            except Exception as error:

                error_message = (
                    "Something went wrong while processing "
                    "your question."
                )

                st.error(error_message)

                with st.expander("Technical error details"):
                    st.exception(error)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message,
                    "visualization": None
                })


