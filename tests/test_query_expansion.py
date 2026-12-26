
import ollama

from rag.query_expansion import expand_query
from rag.vector_store import collection
from config.settings import EMBEDDING_MODEL


def retrieve_documents(query, section=None, top_k=3):
    """Retrieve documents using a single search query."""

    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=query
    )

    params = {
        "query_embeddings": [response["embeddings"][0]],
        "n_results": top_k
    }

    if section:
        params["where"] = {"section": section}

    results = collection.query(**params)

    documents = []

    for i in range(len(results["documents"][0])):
        documents.append({
            "id": results["ids"][0][i],
            "page": results["metadatas"][0][i]["page"],
            "section": results["metadatas"][0][i]["section"],
            "distance": results["distances"][0][i],
            "text": results["documents"][0][i]
        })

    return documents


def evaluate_query(question):
    print("\n" + "=" * 60)
    print("QUESTION:", question)
    print("=" * 60)

    # Method A: Original query only
    original_results = retrieve_documents(
        question,
        section="Attendance"
    )

    # Method B: Original query + expanded queries
    expanded_queries = expand_query(question)
    all_queries = [question] + expanded_queries

    expanded_results = {}

    for search_query in all_queries:
        results = retrieve_documents(
            search_query,
            section="Attendance"
        )

        for result in results:
            expanded_results[result["id"]] = result

    # Display expanded queries
    print("\nGenerated queries:")
    for query in expanded_queries:
        print("-", query)

    # Compare results
    original_ids = {doc["id"] for doc in original_results}
    expanded_ids = set(expanded_results.keys())

    print("\n--- METHOD A: Original Query ---")
    for doc in original_results:
        print(
            f"Page: {doc['page']} | "
            f"Distance: {doc['distance']:.4f}"
        )

    print("\n--- METHOD B: Query Expansion ---")
    for doc in expanded_results.values():
        print(
            f"Page: {doc['page']} | "
            f"Distance: {doc['distance']:.4f}"
        )

    # Compare unique retrievals
    print("\n--- COMPARISON ---")
    print("Original unique chunks:", len(original_ids))
    print("Expanded unique chunks:", len(expanded_ids))
    print("New chunks discovered:", len(expanded_ids - original_ids))

    if expanded_ids - original_ids:
        print("\nExpansion discovered additional chunks!")
    else:
        print("\nExpansion did not discover additional chunks.")


if __name__ == "__main__":

    test_questions = [
        "What is the company's attendance policy?",
        "What should I do if I cannot come to work because of an emergency?",
        "When should I inform my manager about being absent?",
        "What happens if an employee misses work without informing the company?"
    ]

    for question in test_questions:
        evaluate_query(question)
