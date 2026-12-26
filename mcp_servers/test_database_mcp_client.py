
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_servers.database_mcp_server"]
    )

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("\nConnected to Company Database MCP Server!")

            # Discover available tools
            result = await session.list_tools()

            print("\nAvailable MCP Tools:")
            print("--------------------")

            for tool in result.tools:
                print(f"\nTool: {tool.name}")
                print(f"Description: {tool.description}")

            # Test employee count tool
            
            print("\nTesting MCP Tool Execution:")
            print("---------------------------")

            # 1. Employee count
            result = await session.call_tool("employee_count")
            print("\n1. Employee Count:")
            print(result.content)

            # 2. Highest-paid employee
            result = await session.call_tool("highest_paid_employee")
            print("\n2. Highest-Paid Employee:")
            print(result.content)

            # 3. Department salary summary
            result = await session.call_tool("department_salary_summary")
            print("\n3. Department Salary Summary:")
            print(result.content)

            # 4. Employee attendance
            result = await session.call_tool(
                "employee_attendance",
                arguments={
                    "name": "Priya",
                    "date": "2026-12-14"
                }
            )
            print("\n4. Priya's Attendance:")
            print(result.content)

            # 5. Employee salary history
            result = await session.call_tool(
                "employee_salary_history",
                arguments={"name": "Arun"}
            )
            print("\n5. Arun's Salary History:")
            print(result.content)

            print("\n6. Department Salary Analysis:")
            result = await session.call_tool("department_salary_analysis", {})
            print(result.content)

            print("\n7. Employee Department Summary:")
            result = await session.call_tool("employee_department_summary", {})
            print(result.content)

            print("\n8. Daily Attendance Summary:")
            result = await session.call_tool("daily_attendance_summary", {})
            print(result.content)

            print("\n9. Total Salary Expenditure:")
            result = await session.call_tool("total_salary_expenditure", {})
            print(result.content)

if __name__ == "__main__":
    asyncio.run(main())
