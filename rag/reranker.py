

from sentence_transformers import CrossEncoder

reranker_model = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


def rerank_documents(
    question: str,
    documents: list,
    top_k: int = 3,
    min_score: float = None
):
    """Rerank documents and optionally filter by relevance."""

    if not documents:
        return []

    pairs = [
        [question, document["text"]]
        for document in documents
    ]

    scores = reranker_model.predict(pairs)

    reranked_results = []

    for document, score in zip(documents, scores):

        result = document.copy()
        result["rerank_score"] = float(score)

        reranked_results.append(result)

    # Sort from highest to lowest relevance
    reranked_results.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    # Apply threshold only when provided
    if min_score is not None:
        reranked_results = [
            result
            for result in reranked_results
            if result["rerank_score"] >= min_score
        ]

    return reranked_results[:top_k]




if __name__ == "__main__":

    from rag.search import search_documents

    question = input("Enter your question: ")

    # Retrieve 5 candidates from ChromaDB
    retrieved_documents = search_documents(
        question,
        top_k=5
    )

    # Rerank and select the top 3
    reranked_documents = rerank_documents(
        question,
        retrieved_documents,
        top_k=3
    )

    print("\n========== RERANKED RESULTS ==========\n")

    for index, result in enumerate(reranked_documents, start=1):
        print(f"Result {index}")
        print(f"Source: {result['source']}")
        print(f"Page: {result['page']}")
        print(f"Original distance: {result['distance']:.4f}")
        print(f"Reranking score: {result['rerank_score']:.4f}")
        print(f"Content: {result['text'][:500]}")
        print("-" * 60)
