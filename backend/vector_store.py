
from uuid import uuid5, NAMESPACE_URL

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)

client = QdrantClient(path="./qdrant_data")

COLLECTION_NAME = "research_documents"


def create_collection():

    if not client.collection_exists(COLLECTION_NAME):

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=384,
                distance=Distance.COSINE
            )
        )

        print("New Qdrant collection created!")

    else:
        print("Existing Qdrant collection found!")


def store_embeddings(chunks, embeddings, filename, user_id):

    points = []

    for i, chunk in enumerate(chunks):

        # Include user ID to prevent different users
        # from generating the same Qdrant point ID.
        unique_id = str(uuid5(
            NAMESPACE_URL,
            f"{user_id}:{filename}:{chunk['page']}:{i}"
        ))

        points.append(
            PointStruct(
                id=unique_id,
                vector=embeddings[i].tolist(),
                payload={
                    "text": chunk["text"],
                    "page": chunk["page"],
                    "filename": filename,
                    "chunk_index": i,
                    "user_id": user_id
                }
            )
        )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points
    )

    print(f"Stored embeddings for user {user_id}!")


def close_database():
    client.close()
