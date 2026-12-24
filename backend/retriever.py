
from backend.embedder import model
from backend.vector_store import client, COLLECTION_NAME

from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue
)


def search_documents(question, limit=3, user_id=None):

    question_embedding = model.encode(question).tolist()

    search_filter = None

    if user_id is not None:
        search_filter = Filter(
            must=[
                FieldCondition(
                    key="user_id",
                    match=MatchValue(value=user_id)
                )
            ]
        )

    results = client.query_points(
        collection_name=COLLECTION_NAME,
        query=question_embedding,
        query_filter=search_filter,
        limit=limit
    ).points

    retrieved_chunks = []

    for result in results:

        retrieved_chunks.append({
            "text": result.payload["text"],
            "page": result.payload["page"],
            "filename": result.payload["filename"],
            "score": result.score
        })

    return retrieved_chunks


def search_documents_balanced(
    question,
    per_document=3,
    user_id=None
):

    question_embedding = model.encode(question).tolist()

    # Discover documents belonging to this user only.
    scroll_filter = None

    if user_id is not None:
        scroll_filter = Filter(
            must=[
                FieldCondition(
                    key="user_id",
                    match=MatchValue(value=user_id)
                )
            ]
        )

    filenames = set()
    offset = None

    while True:

        records, next_offset = client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=scroll_filter,
            limit=500,
            offset=offset,
            with_payload=["filename"],
            with_vectors=False
        )

        for record in records:
            filenames.add(record.payload["filename"])

        if next_offset is None:
            break

        offset = next_offset

    retrieved_chunks = []
    seen_texts = set()

    for filename in sorted(filenames):

        conditions = [
            FieldCondition(
                key="filename",
                match=MatchValue(value=filename)
            )
        ]

        if user_id is not None:
            conditions.append(
                FieldCondition(
                    key="user_id",
                    match=MatchValue(value=user_id)
                )
            )

        document_filter = Filter(must=conditions)

        results = client.query_points(
            collection_name=COLLECTION_NAME,
            query=question_embedding,
            query_filter=document_filter,
            limit=per_document
        ).points

        for result in results:

            text = result.payload["text"].strip()

            if text in seen_texts:
                continue

            seen_texts.add(text)

            retrieved_chunks.append({
                "text": text,
                "page": result.payload["page"],
                "filename": filename,
                "score": result.score
            })

    return retrieved_chunks
