
import chromadb
import ollama

from config.settings import CHROMA_DB_PATH, EMBEDDING_MODEL


# Initialize persistent ChromaDB storage
client = chromadb.PersistentClient(
    path=str(CHROMA_DB_PATH)
)

# Create or access the document collection
collection = client.get_or_create_collection(
    name="company_documents"
)


def generate_embedding(text: str):
    """Convert text into a numerical embedding using Ollama."""

    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input=text
    )

    return response["embeddings"][0]


def store_chunks(chunks):
    """Generate embeddings and store document chunks in ChromaDB."""

    if not chunks:
        print("No chunks available to store.")
        return

    # Remove previous copy of these sources to avoid duplicates
    sources = list(set(chunk["source"] for chunk in chunks))

    for source in sources:
        collection.delete(
            where={"source": source}
        )

    for index, chunk in enumerate(chunks):
        embedding = generate_embedding(chunk["text"])

        collection.add(
            ids=[f"{chunk['source']}_{index}"],
            documents=[chunk["text"]],
            embeddings=[embedding],
           metadatas=[{
    "source": chunk["source"],
    "page": chunk["page"],
    "section": chunk["section"]
}]
        )

    print(f"Successfully stored {len(chunks)} chunks in ChromaDB!")


if __name__ == "__main__":
    print("ChromaDB collection initialized!")
    print("Collection name:", collection.name)
    print("Existing documents:", collection.count())

if __name__ == "__main__":
    print("ChromaDB collection:", collection.name)
    print("Total chunks:", collection.count())

    results = collection.get(
        where={"section": "Attendance"},
        include=["documents", "metadatas"]
    )

    print("\nAttendance chunks:")

    for index, metadata in enumerate(results["metadatas"]):
        print(f"\nChunk {index + 1}")
        print("Page:", metadata["page"])
        print("Section:", metadata["section"])
        print("Content:", results["documents"][index][:300])