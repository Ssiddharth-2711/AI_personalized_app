
import chromadb


client = chromadb.PersistentClient(
    path="rag/vector_db"
)

collection = client.get_collection(
    name="learning_documents"
)


# Initial threshold based on our two test results.
# Lower ChromaDB distance means a closer match.
MAX_DISTANCE = 1.0


def retrieve_context(query: str, top_k: int = 3):
    query = query.strip()

    if not query or collection.count() == 0:
        return []

    top_k = min(max(1, top_k), collection.count())

    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        include=["documents", "distances"]
    )

    documents = results.get("documents", [[]])[0]
    distances = results.get("distances", [[]])[0]

    relevant_documents = []

    print("\nRetrieval diagnostics:")

    for document, distance in zip(documents, distances):
        print(f"Distance: {distance:.4f}")

        if document and distance <= MAX_DISTANCE:
            relevant_documents.append(document)

    return relevant_documents


if __name__ == "__main__":
    query = input("Enter your learning question: ")

    documents = retrieve_context(query, top_k=3)

    print("\nRetrieved Documents:")

    if not documents:
        print("No sufficiently relevant learning material found.")
    else:
        for i, document in enumerate(documents, start=1):
            print(f"\n--- Document {i} ---")
            print(document)