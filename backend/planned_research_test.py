
from backend.research_planner import create_research_plan
from backend.retriever import search_documents_balanced


question = input("\nEnter your research question: ")

# Step 1: Create research plan
print("\nCreating research plan...\n")

plan = create_research_plan(question)

# Step 2: Retrieve evidence for each sub-question
for item in plan["sub_questions"]:

    sub_question = item["question"]

    print("\n" + "=" * 60)
    print("SUB-QUESTION:", sub_question)
    print("=" * 60)

    results = search_documents_balanced(
        sub_question,
        per_document=2
    )

    if not results:
        print("No relevant evidence found.")
        continue

    for i, result in enumerate(results, 1):

        print(f"\nEvidence {i}")
        print("Document:", result["filename"])
        print("Page:", result["page"])
        print("Relevance Score:", round(result["score"], 4))
        print("Passage:", result["text"][:500])

print("\nResearch evidence collection completed!")
