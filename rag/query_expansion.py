import ollama

from config.settings import OLLAMA_MODEL


def expand_query(question: str) -> list:
    """
    Generate alternative search queries
    using the local Ollama model.
    """

    prompt = f"""
You are a search query expansion assistant.

Generate 3 alternative ways to search for the
same information requested in the original question.

Rules:
1. Preserve the original meaning.
2. Use different wording and relevant keywords.
3. Do not introduce company names or placeholders.
4. Do not invent policies or additional topics.
5. Do not answer the question.
6. Return exactly 3 alternative queries.
7. Put each query on a separate line.
8. Do not use numbering or explanations.

Original question:
{question}
"""

    response = ollama.chat(
        model=OLLAMA_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    expanded_queries = response.message.content.strip().split("\n")

    expanded_queries = [
        query.strip()
        for query in expanded_queries
        if query.strip()
    ]

    return expanded_queries[:3]


if __name__ == "__main__":
    question = "What is the company's attendance policy?"

    print("\nOriginal question:")
    print(question)

    print("\nExpanded queries:")

    for query in expand_query(question):
        print("-", query)