
from backend.retriever import search_documents
from backend.vector_store import close_database

question = input("Ask ResearchLens: ")

results = search_documents(question)

print("\nRelevant Evidence:\n")

for i, result in enumerate(results):

    print("Result:", i + 1)
    print("Document:", result["filename"])
    print("Page:", result["page"])
    print("Similarity:", round(result["score"], 3))
    print("Text:", result["text"])
    print("-" * 60)

close_database()
