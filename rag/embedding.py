from sentence_transformers import SentenceTransformer

from rag.document_loader import load_documents, create_chunks


model = SentenceTransformer("all-MiniLM-L6-v2")


def create_embeddings():

    documents = load_documents()

    chunks = create_chunks(documents)

    texts = [
        chunk["text"]
        for chunk in chunks
    ]

    embeddings = model.encode(texts)

    return chunks, embeddings


if __name__ == "__main__":

    chunks, embeddings = create_embeddings()

    print("Total chunks:", len(chunks))

    print("Embedding shape:", embeddings.shape)

    print("\nFirst chunk:")
    print(chunks[0]["text"])

    print("\nFirst embedding:")
    print(embeddings[0])