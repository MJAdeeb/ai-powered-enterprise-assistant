
from rag.search import search_documents
from rag.reranker import rerank_documents

questions = [
    "What is the company's attendance policy?",
    "What are the rules about coming to work?",
    "What should an employee do if they cannot attend work?",
    "What happens if an employee is absent due to an emergency?",
    "When should I inform my manager about being absent?",
    "Employees must be present during scheduled working hours. What is this policy about?"
]

for question in questions:

    print("\n" + "=" * 65)
    print("QUESTION:", question)
    print("=" * 65)

    documents = search_documents(
        question,
        top_k=10,
        section="Attendance"
    )

    results = rerank_documents(
        question,
        documents,
        top_k=3
    )

    for result in results:
        print("Page:", result["page"])
        print("Score:", round(result["rerank_score"], 4))
        print("Content:", result["text"][:250])
        print("-" * 50)
