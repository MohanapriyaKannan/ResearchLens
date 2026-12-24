
from backend.research_planner import create_research_plan


question = input("\nEnter your research question: ")

print("\nCreating research plan...\n")

plan = create_research_plan(question)

print("=" * 55)
print("RESEARCH PLAN")
print("=" * 55)

print("\nOriginal Question:")
print(plan["research_question"])

for item in plan["sub_questions"]:

    print(f"\nSUB-QUESTION {item['id']}")
    print("Question:", item["question"])
    print("Purpose:", item["purpose"])
    print("Expected Evidence:", item["expected_evidence"])

print("\n" + "=" * 55)
