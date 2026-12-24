
import json

from backend.llm import generate_with_retry


def verify_relationship(comparison):

    finding_a = comparison["finding_a"]
    finding_b = comparison["finding_b"]

    prompt = f"""
You are an independent research relationship verification system.

Your job is to check whether the classification assigned
to two research findings is logically justified.

TOPIC:
{comparison["topic"]}

FINDING A:
Document: {finding_a["document"]}
Claim: {finding_a["claim"]}
Individual evidence verification:
{finding_a["verification"]}

FINDING B:
Document: {finding_b["document"]}
Claim: {finding_b["claim"]}
Individual evidence verification:
{finding_b["verification"]}

ORIGINAL CLASSIFICATION:
{comparison["original_classification"]}

REASON GIVEN:
{comparison["reason"]}

CONTEXT DIFFERENCES:
{comparison["context_differences"]}

CLASSIFICATION RULES:

AGREEMENT:
Both findings address a sufficiently similar question
and support compatible conclusions.

PARTIAL_AGREEMENT:
The findings overlap in some conclusions but differ
in other meaningful aspects.

CONTRADICTION:
The findings make directly opposing claims about the
same or sufficiently comparable outcome under
comparable conditions.

NOT_COMPARABLE:
The findings address different questions, outcomes,
research scopes, or contexts, so their conclusions
cannot be meaningfully compared.

INSUFFICIENT_EVIDENCE:
There is not enough information to establish the
relationship reliably.

IMPORTANT:
1. Both findings being individually supported does NOT
   automatically mean they agree.
2. Sharing the same broad technology or topic does NOT
   automatically make findings comparable.
3. Different methods or datasets do not automatically
   mean contradiction.
4. Do not invent experimental details.
5. Do not upgrade a classification without evidence.
6. Prefer NOT_COMPARABLE when the research questions
   or outcomes are materially different.
7. If either finding is not SUPPORTED, use
   INSUFFICIENT_EVIDENCE.

Return ONLY valid JSON:

{{
    "verified_classification": "NOT_COMPARABLE",
    "relationship_verified": true,
    "reason": "Explain why this classification is justified.",
    "comparison_basis": "Explain whether both findings address the same research outcome.",
    "missing_information": [
        "Information needed for a stronger comparison"
    ]
}}
"""

    response = generate_with_retry(prompt, json_mode=True)

    return json.loads(response.text)
