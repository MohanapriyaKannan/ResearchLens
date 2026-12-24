
from backend.retriever import search_documents
from backend.llm import generate_answer
from backend.vector_store import close_database

try:
    question = input("Ask ResearchLens: ")

    # Step 1: Retrieve relevant evidence
    results = search_documents(question, limit=3)

    if not results:
        print("No relevant evidence found.")
    else:
        # Step 2: Generate an answer using the evidence
        answer = generate_answer(question, results)

        print("\n========== RESEARCHLENS ANSWER ==========\n")
        print(answer)

        print("\n========== SOURCE REFERENCES ==========\n")

        for i, result in enumerate(results):
            print(
                f"[Evidence {i + 1}] "
                f"{result['filename']} - Page {result['page']}"
            )

finally:
    close_database()
