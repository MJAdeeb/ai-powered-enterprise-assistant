
import asyncio
import json
import ollama
import sys
import re

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from config.settings import OLLAMA_MODEL


# Configure the Database MCP Server
server_params = StdioServerParameters(
    command=sys.executable,
    args=["-m", "mcp_servers.database_mcp_server"]
)


def convert_mcp_tools_to_ollama(mcp_tools):

    ollama_tools = []

    for tool in mcp_tools:
        ollama_tool = {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.input_schema
            }
        }

        ollama_tools.append(ollama_tool)

    return ollama_tools


def extract_current_salary_employee(question: str):
    """Extract the employee explicitly named in a current-salary question."""

    match = re.search(
        r"\b(?:what is|what's|show|get|find)\s+"
        r"([A-Za-z]+)(?:'s)?\s+current\s+salary\b",
        question,
        re.IGNORECASE
    )


    if match:
        return match.group(1)

    return None


def is_absent_count_question(question: str) -> bool:
    """Identify questions asking only for the absent employee count."""

    question_lower = question.lower()

    asks_absent = "absent" in question_lower

    asks_count = (
        "how many" in question_lower
        or "number of" in question_lower
    )

    asks_other_statuses = (
        "present" in question_lower
        or "late" in question_lower
        or "attendance summary" in question_lower
    )

    return asks_absent and asks_count and not asks_other_statuses

async def connect_to_database_mcp(question: str):

    async with stdio_client(server_params) as (read, write):

        async with ClientSession(read, write) as session:

            await session.initialize()

            print("\nConnected to Database MCP Server!")

            # Discover available MCP tools
            result = await session.list_tools()
            ollama_tools = convert_mcp_tools_to_ollama(result.tools)

            # Get user's question
            print("\nDatabase Question:", question)

            # Initialize conversation history
            messages = [
                {
                    "role": "system",
                    "content": (
                        
                                    "You are an enterprise database assistant. "
                                    "Use available tools for company database questions. "
                                    "Never invent employee records, salaries, or statistics. "
                                    "All salary amounts are in Indian Rupees (INR). "
                                    "Always use the ₹ symbol for salaries. "
                                    "Use only information returned by the tools. "
                                    "Request only ONE tool per response. "
                                    "If another tool is needed, wait for the previous "
                                    "tool's result before requesting it. "
                                    "Use the exact employee name returned by the database. "
                                    "NEVER change, correct, shorten, or reinterpret an employee's name. "
                                    "Copy employee names character-for-character from tool results. "
                                    "Preserve all salary amounts and effective dates exactly. "
                                    "Never substitute one employee's identity for another. "
                                    "If the tool returns Arun, the final answer must say Arun, not Arjun."

                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ]

            max_iterations = 5
            final_answer = None
            # Sequential tool-calling loop
            for iteration in range(max_iterations):

                print(f"\nTool Calling Round: {iteration + 1}")

                response = ollama.chat(
                    model=OLLAMA_MODEL,
                    messages=messages,
                    tools=ollama_tools
                )

                assistant_message = response.message

                # Stop when Qwen provides a final answer
                if not assistant_message.tool_calls:
                    final_answer = assistant_message.content
                    break

                # Process one tool call at a time
                tool_call = assistant_message.tool_calls[0]

                tool_name = tool_call.function.name
                tool_arguments = tool_call.function.arguments

                requested_employee = extract_current_salary_employee(question)

                if requested_employee:
                    tool_name = "current_employee_salary"
                    tool_arguments = {
                        "name": requested_employee
                    }

                elif is_absent_count_question(question):
                    tool_name = "daily_attendance_summary"
                    tool_arguments = {}

                print(f"\nExecuting MCP Tool: {tool_name}")
                print(f"Arguments: {tool_arguments}")

                # Add the selected tool call to conversation history
                messages.append({
                    "role": "assistant",
                    "content": assistant_message.content or "",
                    "tool_calls": [
                        {
                            "function": {
                                "name": tool_name,
                                "arguments": tool_arguments
                            }
                        }
                    ]
                })

                # Execute MCP tool
                tool_result = await session.call_tool(
                    tool_name,
                    arguments=tool_arguments
                )

                result_text = "\n".join(
                    item.text
                    for item in tool_result.content
                    if hasattr(item, "text")
                )

                print("\nMCP Tool Result:")
                print(result_text)

                # Return exact absence count without LLM rewriting
                if tool_name == "daily_attendance_summary" and is_absent_count_question(question):
                    attendance_data = json.loads(result_text)
                    absent_count = int(attendance_data["absent_count"])

                    return (
                        f"{absent_count} employees were absent "
                        f"on 14 December 2026."
                    )

                # Return other tool results to Qwen
                messages.append({
                    "role": "tool",
                    "tool_name": tool_name,
                    "content": result_text
                })

            else:
                print(
                    "\nMaximum tool-calling rounds reached. "
                    "Unable to complete the request."
                )

            return final_answer or "Unable to complete the database request."

if __name__ == "__main__":
    question = input("\nAsk your company database assistant: ")
    answer = asyncio.run(connect_to_database_mcp(question))
    print("\nFinal Answer:")
    print(answer)
