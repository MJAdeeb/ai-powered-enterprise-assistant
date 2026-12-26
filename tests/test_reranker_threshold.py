
from rag.hybrid_search import hybrid_search
from rag.reranker import rerank_documents


test_questions = [
    (
        "What are the rules for handling confidential company information?",
        "Confidentiality and data protection"
    ),
    (
        "What should I do if I experience workplace harassment?",
        "Workplace harassment"
    ),
    (
        "What should I do if someone threatens me at work?",
        "Workplace violence"
    ),
    (
        "What is the company's attendance policy?",
        "Attendance"
    )
]

thresholds = [None, 0, 0.5, 1.0]

for question, section in test_questions:

    print("\n" + "#" * 60)
    print("QUESTION:", question)
    print("SECTION:", section)

    documents = hybrid_search(
        question,
        top_k=10,
        section=section
    )

    for threshold in thresholds:

        results = rerank_documents(
            question,
            documents,
            top_k=10,
            min_score=threshold
        )

        print("\nThreshold:", threshold)
        print("Documents retained:", len(results))

        for result in results:
            print(
                f"Page: {result['page']} | "
                f"Score: {result['rerank_score']:.4f}"
            )
