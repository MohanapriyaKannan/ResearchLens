
import os
import time
from google import genai

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not set!")

client = genai.Client(api_key=api_key)

MODEL = "gemini-3.8-flash"



def generate_with_retry(prompt, max_attempts=4, json_mode=False):
    """Retry Gemini requests when temporary server errors occur."""

    for attempt in range(max_attempts):
        try:
            if json_mode:
                return client.models.generate_content(
                    model=MODEL,
                    contents=prompt,
                    config={"response_mime_type": "application/json"}
                )

            return client.models.generate_content(
                model=MODEL,
                contents=prompt
            )

        except Exception as error:

            status_code = (
                getattr(error, "code", None)
                or getattr(error, "status_code", None)
            )

            if status_code not in (429, 500, 502, 503, 504):
                raise

            if attempt == max_attempts - 1:
                raise

            wait_time = 2 ** (attempt + 1)

            print(
                f"Gemini temporarily unavailable. "
                f"Retrying in {wait_time} seconds..."
            )

            time.sleep(wait_time)

def generate_answer(question, retrieved_chunks):

    context = ""

    for i, chunk in enumerate(retrieved_chunks):
        context += f"""
[Evidence {i + 1}]
Document: {chunk['filename']}
Page: {chunk['page']}
Text: {chunk['text']}
"""

    prompt = f"""
You are ResearchLens, an evidence-based research assistant.

Answer using ONLY the retrieved evidence.

Rules:
1. Never invent facts.
2. If evidence is insufficient, say so.
3. Cite passages using [Evidence 1], [Evidence 2], etc.
4. Explain conflicting evidence if present.
5. Give a clear, structured answer.

QUESTION:
{question}

RETRIEVED EVIDENCE:
{context}
"""

    response = generate_with_retry(prompt)
    return response.text


def generate_comparison(question, retrieved_chunks):

    context = ""

    for i, chunk in enumerate(retrieved_chunks):
        context += f"""
[Evidence {i + 1}]
Document: {chunk['filename']}
Page: {chunk['page']}
Text: {chunk['text']}
"""

    prompt = f"""
You are ResearchLens, an evidence-based research analyst.

Your task is to compare findings across research papers.

Research Question:
{question}

Retrieved Evidence:
{context}

Instructions:

1. Identify the main claims relevant to the research question.
2. Group claims by their source document.
3. Compare the claims across documents.
4. Identify whether the findings:
   - Agree
   - Partially agree
   - Contradict each other
   - Cannot be compared using the available evidence

5. If findings appear contradictory, investigate possible
   reasons such as:
   - Different datasets
   - Different sample sizes
   - Different evaluation metrics
   - Different experimental conditions
   - Different methodologies

6. Never assume a contradiction merely because two
   papers report different numerical results.

7. Support every important claim with evidence IDs.
   Include the document name and page number.

8. If the evidence is insufficient, clearly say so.
   Never invent missing information.

Use this output structure:

RESEARCH QUESTION:

CLAIMS FROM EACH PAPER:

COMPARISON:

CONTRADICTION STATUS:

POSSIBLE EXPLANATIONS:

FINAL CONCLUSION:

EVIDENCE REFERENCES:
"""

    response = generate_with_retry(prompt)
    return response.text
