
from backend.llm import generate_with_retry


def generate_research_report(question, research_plan, all_evidence):

    context = ""

    for sub_question, evidence_list in all_evidence.items():

        context += f"\n\nRESEARCH AREA: {sub_question}\n"

        for i, item in enumerate(evidence_list, 1):

            context += f"""
[Evidence: {sub_question} - {i}]
Document: {item['filename']}
Page: {item['page']}
Passage: {item['text']}
"""

    prompt = f"""
You are ResearchLens, an evidence-based research analyst.

ORIGINAL RESEARCH QUESTION:
{question}

RESEARCH PLAN:
{research_plan}

RETRIEVED EVIDENCE:
{context}

YOUR TASK:
Generate a comprehensive research report answering
the original research question.

INSTRUCTIONS:

1. Organize the report using the research areas.
2. Answer each sub-question using only its retrieved evidence.
3. Cite every important factual claim using the evidence ID.
4. Include the original PDF filename and page number
   alongside citations.
5. Identify limitations in the available evidence.
6. Do not invent research findings or references.
7. If evidence is insufficient for a question,
   explicitly mention it.
8. Distinguish findings from your own interpretation.

OUTPUT FORMAT:

# Research Report

## 1. Executive Summary

## 2. Detailed Findings

## 3. Comparison and Analysis

## 4. Research Gaps and Limitations

## 5. Conclusion

## 6. Evidence References

Remember: only make claims supported by retrieved evidence.
"""

    response = generate_with_retry(prompt)

    return response.text
