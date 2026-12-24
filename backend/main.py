
from pathlib import Path

from backend.pdf_processor import extract_text
from backend.chunker import create_chunks
from backend.embedder import generate_embeddings
from backend.vector_store import (
    create_collection,
    store_embeddings,
    close_database
)

pdf_folder = Path("documents")


def process_documents():

    create_collection()

    pdf_files = list(pdf_folder.glob("*.pdf"))

    if not pdf_files:
        print("No PDF documents found!")
        return

    for pdf_path in pdf_files:

        print("\nProcessing:", pdf_path.name)

        pages = extract_text(pdf_path)
        chunks = create_chunks(pages)

        embeddings = generate_embeddings(chunks)

        store_embeddings(
            chunks,
            embeddings,
            pdf_path.name
        )

        print("Total pages:", len(pages))
        print("Total chunks:", len(chunks))
        print("Embeddings generated:", len(embeddings))
        print("Stored successfully!")

    print("\nAll documents processed!")


if __name__ == "__main__":
    try:
        process_documents()
    finally:
        close_database()
