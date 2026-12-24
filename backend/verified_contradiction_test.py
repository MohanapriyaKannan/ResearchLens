
from backend.verified_contradictions import verify_detected_contradictions
from backend.vector_store import close_database


try:

    question = input("\nEnter your research question: ")

    print("\nRetrieving research evidence...")

    from backend.retriever import search_documents_balanced

    results = search_documents_balanced(
        question,
        per_document=3
    )

    if not results:

        print("No relevant evidence found.")

    else:

        print("\nDetecting and verifying findings...")

        output = verify_detected_contradictions(
            question,
            results
        )

        print("\n========== VERIFIED RESEARCH ANALYSIS ==========\n")

        for i, item in enumerate(output["comparisons"]):

            print(f"\nCOMPARISON {i + 1}")
            print("Topic:", item["topic"])

            print("\nFINDING A:")
            print(item["finding_a"]["claim"])
            print("Document:", item["finding_a"]["document"])
            print("Evidence IDs:", item["finding_a"]["evidence_ids"])
            print("Verification:", item["finding_a"]["verification"])

            print("\nFINDING B:")
            print(item["finding_b"]["claim"])
            print("Document:", item["finding_b"]["document"])
            print("Evidence IDs:", item["finding_b"]["evidence_ids"])
            print("Verification:", item["finding_b"]["verification"])

            print("\nOriginal classification:",
                item["original_classification"])

            print("Verified classification:",
                item["final_classification"])

            print("Relationship verified:",
                item["relationship_verified"])

            print("Relationship reason:",
                item["relationship_reason"])

            print("Comparison basis:",
                item["comparison_basis"])

            print("\nMissing information:")

            for missing in item["missing_information"]:
                print("-", missing)

            

            
            print("\n" + "=" * 60)

        print("\nOVERALL SUMMARY:")
        print(output["overall_summary"])

finally:
    close_database()
