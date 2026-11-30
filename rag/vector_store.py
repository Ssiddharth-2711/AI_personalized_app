import chromadb

from rag.embedding import create_embeddings


client = chromadb.PersistentClient(
    path="rag/vector_db"
)

collection = client.get_or_create_collection(
    name="learning_documents"
)


# Get chunks and their embeddings
chunks, embeddings = create_embeddings()

print("Total chunks:", len(chunks))
print("Total embeddings:", len(embeddings))


for i, chunk in enumerate(chunks):

    collection.upsert(
        ids=[f"document_{i}"],
        documents=[chunk["text"]],
        embeddings=[embeddings[i].tolist()],
        metadatas=[{
            "filename": chunk["filename"]
        }]
    )


print("Documents stored:", len(chunks))
print("Vector database updated successfully.")