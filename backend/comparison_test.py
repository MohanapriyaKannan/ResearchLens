
from backend.retriever import search_documents_balanced
from backend.llm import generate_comparison
from backend.verifier import verify_comparison
from backend.vector_store import close_database


try:
    question = input("\nEnter your research question: ")

    print("\n1. Retrieving evidence from research papers...")

    results = search_documents_balanced(
        question,
        per_document=3
    )

    if not results:
        print("No relevant evidence found.")

    else:
        print("\n========== RETRIEVED EVIDENCE ==========\n")

        for i, result in enumerate(results):
            print(
                f"[Evidence {i + 1}] "
                f"{result['filename']} - Page {result['page']}"
            )
            print(result["text"][:250])
            print()

        print("\n2. Comparing research findings...")

        comparison = generate_comparison(
            question,
            results
        )

        print("\n========== RESEARCH COMPARISON ==========\n")
        print(comparison)

        print("\n3. Verifying claims using combined evidence...")

        verification_results = verify_comparison(
            comparison,
            results
        )

        print("\n========== FINAL EVIDENCE VERIFICATION ==========\n")

        for i, item in enumerate(verification_results):

            print(f"\nCLAIM {i + 1}:")
            print(item["claim"])

            print("\nEvidence IDs:", item["evidence_ids"])

            for evidence in item["evidence"]:
                print(
                    "Source:",
                    evidence["filename"],
                    "| Page:",
                    evidence["page"]
                )

            print("\nVerdict:", item["verdict"])
            print("Reason:", item["reason"])
            print("-" * 60)

finally:
    close_database()
