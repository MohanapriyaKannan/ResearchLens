
import json

from backend.llm import generate_with_retry


def create_research_plan(question):

    prompt = f"""
You are the Research Planner agent in ResearchLens.

Your job is to break a complex research question
into smaller, independent research questions.

ORIGINAL QUESTION:
{question}

INSTRUCTIONS:

1. Identify the main research aspects in the question.
2. Break the question into 3 to 5 focused sub-questions.
3. Each sub-question must be understandable independently.
4. Avoid duplicate or overlapping questions.
5. Cover all important aspects of the original question.
6. Do not answer the questions.
7. Do not invent research findings.

Return ONLY valid JSON in this format:

{{
    "research_question": "{question}",
    "sub_questions": [
        {{
            "id": 1,
            "question": "A focused research question",
            "purpose": "Why this question needs investigation",
            "expected_evidence": "What kind of evidence should be retrieved"
        }}
    ]
}}
"""

    response = generate_with_retry(
        prompt,
        json_mode=True
    )

    return json.loads(response.text)
