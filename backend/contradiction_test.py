
from backend.retriever import search_documents_balanced
from backend.contradiction_detector import detect_contradictions
from backend.vector_store import close_database


try:

    question = input("\nEnter your research question: ")

    print("\nRetrieving evidence...")

    results = search_documents_balanced(
        question,
        per_document=3
    )

    if not results:
        print("No relevant evidence found.")

    else:

        print("\nDetecting cross-document contradictions...")

        result = detect_contradictions(
            question,
            results
        )

        print("\n========== CONTRADICTION ANALYSIS ==========\n")

        for comparison in result.get("comparisons", []):

            print("\nTopic:", comparison["topic"])

            print("\nFinding A:")
            print(comparison["finding_a"]["claim"])
            print("Document:", comparison["finding_a"]["document"])
            print("Evidence IDs:", comparison["finding_a"]["evidence_ids"])

            print("\nFinding B:")
            print(comparison["finding_b"]["claim"])
            print("Document:", comparison["finding_b"]["document"])
            print("Evidence IDs:", comparison["finding_b"]["evidence_ids"])

            print("\nClassification:", comparison["classification"])
            print("Reason:", comparison["reason"])

            print("\nContext differences:")
            for difference in comparison["context_differences"]:
                print("-", difference)

            print("\n" + "-" * 60)

        print("\nOVERALL SUMMARY:")
        print(result.get("overall_summary", ""))


finally:
    close_database()
