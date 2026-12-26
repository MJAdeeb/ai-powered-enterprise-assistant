
from rag.document_loader import (
    load_pdf_documents,
    split_into_chunks
)

from rag.vector_store import store_chunks


def ingest_documents():
    print("\nStarting document ingestion...")

    # Step 1: Load PDF documents
    documents = load_pdf_documents()
    print(f"Pages extracted: {len(documents)}")

    # Step 2: Split text into chunks
    chunks = split_into_chunks(documents)
    print(f"Chunks generated: {len(chunks)}")

    # Step 3: Generate embeddings and store in ChromaDB
    store_chunks(chunks)

    print("\nDocument ingestion completed!")


if __name__ == "__main__":
    ingest_documents()
