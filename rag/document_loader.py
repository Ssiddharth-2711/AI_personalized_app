from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter


DOCUMENTS_DIR = Path("rag/documents")


def load_documents():

    documents = []

    for file_path in DOCUMENTS_DIR.glob("*.txt"):

        text = file_path.read_text(
            encoding="utf-8"
        )

        documents.append({
            "filename": file_path.name,
            "text": text
        })

    return documents


def create_chunks(documents):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = []

    for document in documents:

        text_chunks = splitter.split_text(
            document["text"]
        )

        for chunk in text_chunks:

            chunks.append({
                "filename": document["filename"],
                "text": chunk
            })

    return chunks