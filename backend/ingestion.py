
from pathlib import Path

from backend.pdf_processor import extract_text
from backend.chunker import create_chunks
from backend.embedder import generate_embeddings
from backend.vector_store import (
    create_collection,
    store_embeddings
)


def process_single_document(pdf_path, user_id):

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(
            f"PDF not found: {pdf_path}"
        )

    if pdf_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    print(f"\nProcessing: {pdf_path.name}")
    print(f"Document owner: {user_id}")

    # Step 1: Ensure Qdrant collection exists.
    create_collection()

    # Step 2: Extract PDF text.
    pages = extract_text(pdf_path)

    if not pages:
        raise ValueError(
            "No extractable text found in this PDF."
        )

    # Step 3: Create chunks.
    chunks = create_chunks(pages)

    if not chunks:
        raise ValueError(
            "No text chunks could be generated."
        )

    # Step 4: Generate embeddings.
    embeddings = generate_embeddings(chunks)

    # Step 5: Store embeddings with user ownership.
    store_embeddings(
        chunks,
        embeddings,
        pdf_path.name,
        user_id
    )

    print("Document successfully indexed!")

    return {
        "filename": pdf_path.name,
        "total_pages": len(pages),
        "total_chunks": len(chunks),
        "total_embeddings": len(embeddings),
        "user_id": user_id,
        "status": "success"
    }
