
from rag.search import search_documents
from rag.reranker import rerank_documents
from rag.section_router import identify_section

test_questions = [
    "What is the company's attendance policy?",
    "What should I do if I experience workplace harassment?",
    "What should I do if someone threatens me at work?",
    "What are the rules for handling confidential company information?",
    "What is the company's favourite food?",
    "How can I repair a motorcycle engine?",
    "What is the current stock price of the company?"
]

for question in test_questions:

    print("\n" + "=" * 70)
    print("QUESTION:", question)
    print("=" * 70)

    selected_section = identify_section(question)

    print("Selected section:", selected_section)

    documents = search_documents(
        question,
        top_k=10,
        section=selected_section
    )

    results = rerank_documents(
        question,
        documents,
        top_k=10
    )

    if not results:
        print("No relevant documents retrieved.")
        continue

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Section:", result["section"])
        print("Page:", result["page"])
        print("Score:", round(result["rerank_score"], 4))
        print("Content:", result["text"][:200])
