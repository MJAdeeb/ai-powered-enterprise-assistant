
import asyncio
import re
from rag.answer_generator import generate_rag_answer
from backend.database_assistant import connect_to_database_mcp
from backend.llm_client import generate_response





def classify_question(question: str) -> str:
    import re

    q = question.lower()

    # Handbook and policy-related topics
    rag_patterns = [
        r"\battendance policy\b",
        r"\bconfidentiality\b",
        r"\bdata protection rules?\b",
        r"\bharassment\b",
        r"\bworkplace violence\b",
        r"\bcompany policies\b",
        r"\bcompany policy\b",
        r"\bhandbook\b",
        r"\bguidelines?\b",
        r"\bprocedures?\b",
        r"\bparental leave\b",
        r"\bmaternity leave\b",
        r"\bpaternity leave\b",
        r"\bwhat should (an )?employee do\b",
        r"\bhow should employees\b",
    ]

    # Explicit requests for structured company data
    database_patterns = [
        r"\bhighest[- ]paid\b",
        r"\bcurrent salary\b",
        r"\bsalary history\b",
        r"\bsalary of\b",
        r"\bhow many employees\b",
        r"\bemployee count\b",
        r"\bnumber of employees\b",
        r"\bhow many departments\b",
        r"\bdepartment locations?\b",
        r"\bwhich departments\b",
        r"\boffice locations?\b",
        r"\boffices in\b",
        r"\bwhere is the .* department\b",
        r"\bsalary expenditure\b",
        r"\baverage salaries?\b",
        r"\baverage salary\b",
        r"\btotal salary\b",
        r"\bsalary comparison\b",
        r"\bdepartment comparison\b",
        r"\battendance summary\b",
        r"\battendance records?\b",
        r"\bwas \w+ (present|absent|late)\b",
        r"\b(was|is) \w+ present\b",
        r"\b(was|is) \w+ absent\b",
        r"\bhow many .* (present|absent|late)\b",
        r"\bemployees? in (engineering|finance|sales|marketing)\b",
    ]

    has_rag = any(
        re.search(pattern, q)
        for pattern in rag_patterns
    )

    has_database = any(
        re.search(pattern, q)
        for pattern in database_patterns
    )

    # Both sources are required
    if has_rag and has_database:
        return "BOTH"

    # Structured company data
    if has_database:
        return "DATABASE"

    # Handbook questions
    if has_rag:
        return "RAG"

    # Fallback for questions not covered by explicit rules
    prompt = f"""
Classify this enterprise assistant question.

RAG: Company policies, employee handbook, procedures,
workplace guidelines and rules.

DATABASE: Specific employee records, salaries, attendance
records, department information, office locations and analytics.

BOTH: The question explicitly requires both handbook information
and structured company database information.

Return exactly one category: RAG, DATABASE, or BOTH.

Question: {question}

Category:
"""

    result = generate_response(prompt).strip().upper()

    match = re.search(r"\b(RAG|DATABASE|BOTH)\b", result)

    return match.group(1) if match else "RAG"





async def answer_question(
    question: str,
    category: str | None = None
) -> str:
    """
    Main entry point for the Streamlit frontend.
    Accepts a question and returns the assistant's answer.
    """

    if category is None:
        category = classify_question(question)

    print(f"\nDetected Question Type: {category}")

    if category == "RAG":
        answer = generate_rag_answer(question)

    elif category == "DATABASE":
        answer = await connect_to_database_mcp(question)

    
    
    
    else:
        # Step 1: Try deterministic extraction of the two questions
        parts = re.split(
            r"\s*,?\s+\band\b\s+",
            question,
            maxsplit=1,
            flags=re.IGNORECASE
        )

        handbook_question = None
        database_question = None

        if len(parts) == 2:
            first_question = parts[0].strip(" ,;:?!")
            second_question = parts[1].strip(" ,;:?!")

            first_category = classify_question(first_question)
            second_category = classify_question(second_question)

            if (
                first_category == "RAG"
                and second_category == "DATABASE"
            ):
                handbook_question = first_question
                database_question = second_question

            elif (
                first_category == "DATABASE"
                and second_category == "RAG"
            ):
                database_question = first_question
                handbook_question = second_question

        # Step 2: Use LLM extraction only if deterministic
        # extraction could not identify both parts.
        if not handbook_question or not database_question:

            database_question_prompt = f"""
Extract only the employee database question
from the user's request.

Return only the database question.
Do not include handbook or policy questions.
Do not answer the question.

User request:
{question}
"""

            database_question = generate_response(
                database_question_prompt
            ).strip()

            handbook_question = re.sub(
                re.escape(database_question),
                "",
                question,
                flags=re.IGNORECASE
            )

            handbook_question = re.sub(
                r"\b(and|also)\b\s*[,;:]?\s*$",
                "",
                handbook_question,
                flags=re.IGNORECASE
            ).strip(" ,;:?!")

            if not handbook_question:
                handbook_question = question

        print("\nExtracted Handbook Question:")
        print(handbook_question)

        print("\nExtracted Database Question:")
        print(database_question)

        # Step 3: Query both systems independently
        rag_answer = generate_rag_answer(handbook_question)

        database_answer = await connect_to_database_mcp(
            database_question
        )

        # Step 4: Combine without another LLM rewrite
        answer = f"""
### Company Policy

{rag_answer}

### Employee Database Record

{database_answer}
"""


    return answer




# Keep terminal usage available for backend testing
async def run_assistant():
    question = input("\nAsk your Enterprise Assistant: ")

    answer = await answer_question(question)

    print("\n========== ENTERPRISE ASSISTANT ANSWER ==========\n")
    print(answer)


if __name__ == "__main__":
    asyncio.run(run_assistant())
