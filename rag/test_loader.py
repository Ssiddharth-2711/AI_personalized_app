from rag.document_loader import load_documents, create_chunks


documents = load_documents()

print("Documents loaded:", len(documents))

chunks = create_chunks(documents)

print("Total chunks:", len(chunks))

for i, chunk in enumerate(chunks):

    print("\n--- Chunk", i + 1, "---")
    print(chunk["text"])