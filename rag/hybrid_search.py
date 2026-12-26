
from rag.search import search_documents
from rag.bm25_search import search_bm25


def reciprocal_rank_fusion(
    result_lists: list,
    k: int = 60,
    top_k: int = 5
):
    """
    Combine multiple ranked result lists using
    Reciprocal Rank Fusion (RRF).
    """

    fused_scores = {}
    document_lookup = {}

    for results in result_lists:

        for rank, document in enumerate(results, start=1):

            document_id = document["id"]

            # Calculate RRF score
            score = 1 / (k + rank)

            fused_scores[document_id] = (
                fused_scores.get(document_id, 0) + score
            )

            document_lookup[document_id] = document

    # Sort documents by combined RRF score
    ranked_documents = sorted(
        fused_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    final_results = []

    for document_id, score in ranked_documents[:top_k]:

        document = document_lookup[document_id].copy()

        document["rrf_score"] = score

        final_results.append(document)

    return final_results


def hybrid_search(
    query: str,
    top_k: int = 5,
    section: str = None
):
    """Combine vector search and BM25 search."""

    # Step 1: Vector search
    vector_results = search_documents(
        query,
        top_k=top_k,
        section=section
    )

    # Step 2: BM25 keyword search
    keyword_results = search_bm25(
        query,
        top_k=top_k,
        section=section
    )

    # Step 3: Combine rankings using RRF
    hybrid_results = reciprocal_rank_fusion(
        [vector_results, keyword_results],
        top_k=top_k
    )

    return hybrid_results


if __name__ == "__main__":

    question = (
        "What are the rules for handling "
        "confidential company information?"
    )

    results = hybrid_search(
        question,
        top_k=5,
        section="Confidentiality and data protection"
    )

    print("\n========== HYBRID SEARCH RESULTS ==========")

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("Page:", result["page"])
        print("Section:", result["section"])
        print("RRF Score:", round(result["rrf_score"], 6))
        print("Content:", result["text"][:300])
