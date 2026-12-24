
from backend.research_planner import create_research_plan
from backend.retriever import search_documents_balanced
from backend.report_generator import generate_research_report


question = input("\nEnter your research question: ")

# STEP 1: Generate research plan
print("\nCreating research plan...\n")

plan = create_research_plan(question)

all_evidence = {}

# STEP 2: Retrieve evidence for every sub-question
for item in plan["sub_questions"]:

    sub_question = item["question"]

    print("\nResearching:", sub_question)

    evidence = search_documents_balanced(
        sub_question,
        per_document=2
    )

    all_evidence[sub_question] = evidence

    print("Evidence passages found:", len(evidence))


# STEP 3: Generate final research report
print("\nGenerating your research report...\n")

report = generate_research_report(
    question,
    plan,
    all_evidence
)

# STEP 4: Display report
print("\n" + "=" * 65)
print("                 RESEARCHLENS REPORT")
print("=" * 65)

print(report)

print("\n" + "=" * 65)
print("Research completed!")
