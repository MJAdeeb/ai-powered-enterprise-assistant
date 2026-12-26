
import re

from rag.reranker import rerank_documents
from rag.hybrid_search import hybrid_search
from backend.llm_client import generate_response
from rag.section_router import identify_section


def generate_rag_answer(question: str):
    """Generate a grounded answer using retrieved handbook context."""

    # Step 1: Identify the relevant handbook section
    selected_section = identify_section(question)

    print("\nSelected Section:", selected_section)

    # Step 2: Retrieve candidate documents
    retrieved_documents = hybrid_search(
        question,
        top_k=10,
        section=selected_section
    )

    # Step 3: Rerank retrieved documents
    results = rerank_documents(
        question,
        retrieved_documents,
        top_k=4
    )

    if not results:
        return "I could not find relevant information in the documents."

    print("\n========== RERANKING SCORES ==========\n")

    for index, result in enumerate(results, start=1):
        print(f"Result {index}")
        print(f"Page: {result['page']}")
        print(f"Relevance Score: {result['rerank_score']:.4f}")
        print("-" * 40)

    # Step 4: Build context and collect valid citations
    context = ""
    valid_citations = []

    for result in results:
        citation = (
            f"[{result['source']}, p. {result['page']}]"
        )

        if citation not in valid_citations:
            valid_citations.append(citation)

        context += f"""
Source: {result['source']}
Page: {result['page']}
Section: {result.get('section', 'General')}
Content:
{result['text']}
-------------------------
"""

    print("\n========== RETRIEVED CONTEXT ==========\n")
    print(context)
    print("\n=======================================\n")

    citation_list = "\n".join(valid_citations)

    # Step 5: Construct the RAG prompt
    
    # Step 5: Construct the RAG prompt
    prompt = f"""
You are a precise employee handbook assistant.

Your responsibility is to answer employee questions accurately
using ONLY the supplied handbook context.

EMPLOYEE QUESTION:
{question}

HANDBOOK CONTEXT:
{context}

VALID CITATIONS:
{citation_list}

STRICT GROUNDING RULES:

1. Use only facts explicitly supported by the handbook context.

2. Do not use general knowledge, assumptions, personal opinions,
   or information that is not present in the context.

3. Answer only what the employee has asked.
   Do not introduce unrelated policies, examples, procedures,
   warnings, or explanations.

4. Do not add information simply because it seems helpful.
   Every sentence must contribute directly to answering
   the employee's question.

5. Never invent requirements, responsibilities, exceptions,
   procedures, examples, or disciplinary consequences.

6. Preserve the exact meaning of obligation words:
   - "must" means a mandatory requirement.
   - "must not" means a prohibited action.
   - "should" means a recommendation.
   - "may" means possibility or permission, not an obligation.

7. Clearly distinguish between:
   - Employee responsibilities.
   - Company responsibilities.
   - Optional actions.
   - Possible disciplinary consequences.

8. Do not convert company commitments into employee obligations.

9. Do not convert recommendations or optional actions into
   mandatory requirements.

10. Do not exaggerate or strengthen disciplinary consequences.

11. Preserve important conditions and qualifications.
    For example, do not change "as soon as possible" into
    "in advance".

12. If the handbook context does not provide enough information,
    explicitly state that the information is not specified
    in the provided context.

13. Do not contradict yourself.

CITATION RULES:

14. Every factual statement must have a citation.

15. Use only citations from the VALID CITATIONS list.

16. Copy each citation exactly as provided.

17. Place citations immediately after the factual statement
    they support.

18. Never invent a page number or attribute information
    to a page that does not support it.

ANSWER STYLE:

- Be concise and direct.
- Use bullet points when multiple actions or rules are involved.
- Avoid repeating the same information.
- Do not add a conclusion unless it provides useful information.
- Do not mention information that is unrelated to the question.

ANSWER:
"""


    # Step 6: Generate the answer
    answer = generate_response(prompt).strip()

        # Step 7: Validate citations
    citation_pattern = r"\[[^\]]+,\s*p\.\s*\d+\]"

    def validate_citations(response):
        found = re.findall(citation_pattern, response)

        invalid = [
            citation for citation in found
            if citation not in valid_citations
        ]

        return (
            len(found) > 0 and len(invalid) == 0
        )

    citation_validation_passed = validate_citations(answer)

    # Step 8: Retry if citations are missing or invalid
    if not citation_validation_passed:

        print("\nCitation validation failed. Retrying answer generation...")

        retry_prompt = f"""
The previous answer did not contain a valid handbook citation.

Rewrite the answer to the employee's question.

QUESTION:
{question}

HANDBOOK CONTEXT:
{context}

VALID CITATIONS:
{citation_list}

IMPORTANT:
- Use only the handbook context.
- Do not invent information.
- Every factual point must have a valid citation.
- Copy citations exactly from the VALID CITATIONS list.
- If information is unavailable, say so.

PREVIOUS ANSWER:
{answer}

Provide the corrected answer:
"""

        answer = generate_response(retry_prompt).strip()

        # Validate the NEW answer, not the original answer
        citation_validation_passed = validate_citations(answer)

    # Step 9: Final fallback
    if not citation_validation_passed:

        print("\nCitation validation failed after retry.")

        return (
            "I could not generate a properly cited answer "
            "from the retrieved handbook information. "
            "Please try rephrasing your question."
        )

    return answer


if __name__ == "__main__":

    question = input(
        "Ask a question about the employee handbook: "
    )

    answer = generate_rag_answer(question)

    print("\nAI Assistant Answer:\n")
    print(answer)
