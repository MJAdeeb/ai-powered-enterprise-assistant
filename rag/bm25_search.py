
import re
from rank_bm25 import BM25Okapi

from rag.vector_store import collection


def tokenize(text: str) -> list:
    """Convert text into lowercase words."""

    return re.findall(r"\b[a-zA-Z0-9]+\b", text.lower())


def search_bm25(
    query: str,
    top_k: int = 3,
    section: str = None
):
    """Retrieve documents using BM25 keyword ranking."""

    # Step 1: Get documents from ChromaDB
    filters = {"section": section} if section else None

    if filters:
        results = collection.get(
            where=filters,
            include=["documents", "metadatas"]
        )
    else:
        results = collection.get(
            include=["documents", "metadatas"]
        )

    documents = results["documents"]
    metadatas = results["metadatas"]
    ids = results["ids"]

    if not documents:
        return []

    # Step 2: Tokenize all documents
    tokenized_documents = [
        tokenize(document) for document in documents
    ]

    # Step 3: Build BM25 index
    bm25 = BM25Okapi(tokenized_documents)

    # Step 4: Tokenize the search query
    tokenized_query = tokenize(query)

    # Step 5: Calculate BM25 scores
    scores = bm25.get_scores(tokenized_query)

    # Step 6: Rank documents by score
    ranked_indices = sorted(
        range(len(scores)),
        key=lambda index: scores[index],
        reverse=True
    )

    search_results = []

    for index in ranked_indices[:top_k]:

        if scores[index] <= 0:
            continue

        search_results.append({
            "id": ids[index],
            "text": documents[index],
            "source": metadatas[index]["source"],
            "page": metadatas[index]["page"],
            "section": metadatas[index].get("section", "General"),
            "bm25_score": float(scores[index])
        })

    return search_results


if __name__ == "__main__":

    question = "What are the rules for handling confidential company information?"

    results = search_bm25(
        question,
        top_k=3,
        section="Confidentiality and data protection"
    )

    print("\nBM25 Search Results:")

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Page:", result["page"])
        print("Section:", result["section"])
        print("BM25 Score:", round(result["bm25_score"], 4))
        print("Content:", result["text"][:300])
