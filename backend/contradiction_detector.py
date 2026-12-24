
import json

from backend.llm import generate_with_retry


def detect_contradictions(question, retrieved_chunks):

    # Organize retrieved evidence by document
    document_evidence = {}

    for i, chunk in enumerate(retrieved_chunks):

        filename = chunk["filename"]

        if filename not in document_evidence:
            document_evidence[filename] = []

        document_evidence[filename].append({
            "evidence_id": i + 1,
            "page": chunk["page"],
            "text": chunk["text"]
        })

    # Prepare evidence for the LLM
    evidence_context = ""

    for filename, passages in document_evidence.items():

        evidence_context += f"\nDOCUMENT: {filename}\n"

        for passage in passages:
            evidence_context += f"""
[Evidence {passage['evidence_id']}]
Page: {passage['page']}
Passage: {passage['text']}
"""

    prompt = f"""
You are the contradiction detection component of ResearchLens.

Your task is to identify conflicting research findings across
different research documents.

RESEARCH QUESTION:
{question}

RETRIEVED EVIDENCE:
{evidence_context}

ANALYSIS INSTRUCTIONS:

1. Extract meaningful research findings from each document.
2. Compare findings from different documents.
3. Compare only findings that address the same or closely related
   research question, outcome, or hypothesis.
4. Identify whether the findings agree, partially agree,
   genuinely contradict, or cannot be compared.
5. Check differences in datasets, experimental conditions,
   methods, metrics, and research scope.
6. Do not assume that different conclusions automatically
   represent contradictions.
7. Do not invent research findings.
8. Every finding must reference its original evidence ID.
9. If evidence is insufficient, explicitly say so.

CLASSIFICATION:

AGREEMENT:
Both documents support compatible findings.

PARTIAL_AGREEMENT:
Some aspects agree, while others differ.

CONTRADICTION:
The documents provide directly conflicting findings
on a comparable research question under sufficiently
similar conditions.

NOT_COMPARABLE:
The documents address different questions, contexts,
or research scopes.

INSUFFICIENT_EVIDENCE:
The available passages do not establish a reliable comparison.

Return ONLY valid JSON in this format:

{{
    "comparisons": [
        {{
            "topic": "Research topic being compared",
            "finding_a": {{
                "document": "Document A",
                "claim": "Finding from document A",
                "evidence_ids": [1]
            }},
            "finding_b": {{
                "document": "Document B",
                "claim": "Finding from document B",
                "evidence_ids": [2]
            }},
            "classification": "AGREEMENT",
            "reason": "Explain the comparison",
            "context_differences": [
                "Relevant difference in dataset, method, metric, or scope"
            ]
        }}
    ],
    "overall_summary": "Summary of the cross-document analysis"
}}

If no comparable findings exist, return an empty comparisons array.
"""

    response = generate_with_retry(prompt, json_mode=True)

    return json.loads(response.text)
