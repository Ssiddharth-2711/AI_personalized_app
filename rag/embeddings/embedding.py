from sentence_transformers import SentenceTransformer

from rag.document_loader import load_documents


MODEL_NAME = "all-MiniLM-L6-v2"

model = SentenceTransformer(MODEL_NAME)


def create_embeddings():

    documents = load_documents()

    texts = [
        document["text"]
        for document in documents
    ]

    embeddings = model.encode(texts)

    return embeddings


if __name__ == "__main__":

    documents = load_documents()

    embeddings = create_embeddings()

    print("Total chunks:", len(documents))
    print("Embedding shape:", embeddings.shape)

    print("\nFirst chunk:\n")
    print(documents[0]["text"])

    print("\nFirst embedding:\n")
    print(embeddings[0])