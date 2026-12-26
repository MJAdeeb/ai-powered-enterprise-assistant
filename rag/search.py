import ollama

from rag.vector_store import collection
from config.settings import EMBEDDING_MODEL
from rag.query_expansion import expand_query


def search_documents(
    query: str,
    top_k: int = 3,
    section: str = None
):
    """Search using the original and expanded queries."""

    # Step 1: Generate alternative queries
    expanded_queries = expand_query(query)

    all_queries = [query] + expanded_queries

    # Step 2: Retrieve documents for every query
    unique_documents = {}

    for search_query in all_queries:

        response = ollama.embed(
            model=EMBEDDING_MODEL,
            input=search_query
        )

        query_embedding = response["embeddings"][0]

        query_params = {
            "query_embeddings": [query_embedding],
            "n_results": top_k
        }

        if section:
            query_params["where"] = {
                "section": section
            }

        results = collection.query(**query_params)

        # Step 3: Combine results and remove duplicates
        for index in range(len(results["documents"][0])):

            metadata = results["metadatas"][0][index]
            document = results["documents"][0][index]

            document_id = results["ids"][0][index]

            unique_documents[document_id] = {
                "id": document_id,
                "text": document,
                "source": metadata["source"],
                "page": metadata["page"],
                "section": metadata.get("section", "General"),
                "distance": results["distances"][0][index]
            }

    # Step 4: Return unique retrieved documents
    return list(unique_documents.values())


if __name__ == "__main__":

    question = "What happens if an employee misses work without informing the company?"

    results = search_documents(
        question,
        top_k=3,
        section="Attendance"
    )

    print("\nRetrieved Documents:")

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print("Page:", result["page"])
        print("Section:", result["section"])
        print("Distance:", result["distance"])
        print("Content:", result["text"][:300])