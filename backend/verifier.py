
import json
import re

from backend.llm import generate_with_retry


VALID_VERDICTS = {
    "SUPPORTED",
    "PARTIALLY_SUPPORTED",
    "UNSUPPORTED",
    "CONTRADICTED"
}


def get_json_response(response_text):
    """Convert the model's JSON response into Python data."""

    text = response_text.strip()

    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    return json.loads(text)


def format_evidence(retrieved_chunks):
    """Format evidence passages with stable evidence IDs."""

    evidence_text = ""

    for i, chunk in enumerate(retrieved_chunks, 1):
        evidence_text += f"""
[Evidence {i}]
Document: {chunk['filename']}
Page: {chunk['page']}
Passage: {chunk['text']}
"""

    return evidence_text


def extract_claims(research_content, retrieved_chunks):
    """Extract factual claims and identify relevant evidence IDs."""

    evidence_text = format_evidence(retrieved_chunks)

    prompt = f"""
You are the claim extraction component of ResearchLens.

Extract distinct, verifiable factual claims from the research content.

RESEARCH CONTENT:
{research_content}

AVAILABLE EVIDENCE:
{evidence_text}

Return ONLY a JSON array:

[
    {{
        "claim": "A distinct factual claim",
        "evidence_ids": [1, 2]
    }}
]

RULES:
1. Extract factual claims that can be checked against evidence.
2. Ignore headings, opinions and general transitions.
3. Include claims about methods, findings, limitations and comparisons.
4. Associate each claim with all relevant evidence IDs.
5. Use only valid evidence IDs from the available evidence.
6. Do not invent claims or evidence IDs.
7. If no relevant evidence exists, use an empty evidence_ids array.
8. Avoid duplicate claims.
9. Return [] if there are no verifiable factual claims.
"""

    response = generate_with_retry(prompt, json_mode=True)

    return get_json_response(response.text)


def verify_claims_batch(claims_with_evidence):
    """
    Verify multiple claims in a single Gemini API request.

    Each item contains:
    {
        "claim": "...",
        "evidence": [...]
    }
    """

    if not claims_with_evidence:
        return []

    verification_input = []

    for index, item in enumerate(claims_with_evidence, 1):

        evidence_text = ""

        for evidence in item["evidence"]:
            evidence_text += f"""
Document: {evidence['filename']}
Page: {evidence['page']}
Passage: {evidence['text']}
"""

        verification_input.append({
            "claim_id": index,
            "claim": item["claim"],
            "evidence": evidence_text or "No evidence available."
        })

    prompt = f"""
You are the independent evidence verification agent of ResearchLens.

Your task is to verify multiple factual claims using their
provided research evidence.

CLAIMS AND EVIDENCE:
{json.dumps(verification_input, indent=2)}

For EACH claim, evaluate the COMPLETE set of its evidence.

Choose exactly one verdict:

SUPPORTED:
All important parts of the claim are supported by the evidence.

PARTIALLY_SUPPORTED:
Some important parts are supported, but other parts lack
sufficient support.

UNSUPPORTED:
The evidence does not provide sufficient support for the claim.

CONTRADICTED:
The evidence directly conflicts with the claim.

RULES:
1. Verify every claim independently.
2. Evaluate all evidence passages for a claim together.
3. Do not mix evidence belonging to different claims.
4. A claim comparing multiple papers may need evidence from both.
5. Do not mark a claim SUPPORTED if an important part is unsupported.
6. Missing evidence is not the same as contradictory evidence.
7. Do not invent facts.
8. Use only the provided passages.
9. Return exactly one result for every claim ID.
10. Preserve the original claim IDs.

Return ONLY valid JSON in this format:

{{
    "results": [
        {{
            "claim_id": 1,
            "verdict": "SUPPORTED",
            "reason": "Explanation based on the supplied evidence."
        }}
    ]
}}
"""

    response = generate_with_retry(prompt, json_mode=True)

    parsed = get_json_response(response.text)

    if isinstance(parsed, dict):
        results = parsed.get("results", [])
    elif isinstance(parsed, list):
        results = parsed
    else:
        results = []

    # Match results using claim IDs.
    result_map = {}

    for result in results:

        claim_id = result.get("claim_id")

        if not isinstance(claim_id, int) or isinstance(claim_id, bool):
            continue

        verdict = result.get("verdict", "UNKNOWN").upper()

        if verdict not in VALID_VERDICTS:
            verdict = "UNKNOWN"

        result_map[claim_id] = {
            "verdict": verdict,
            "reason": result.get(
                "reason",
                "No explanation returned."
            )
        }

    final_results = []

    for index, item in enumerate(claims_with_evidence, 1):

        result = result_map.get(index)

        if result is None:
            result = {
                "verdict": "UNKNOWN",
                "reason": "The verification agent did not return a result for this claim."
            }

        final_results.append(result)

    return final_results


def prepare_claims_for_verification(research_content, retrieved_chunks):
    """Extract claims and prepare their associated evidence."""

    claims = extract_claims(research_content, retrieved_chunks)

    prepared_claims = []
    seen_claims = set()

    for item in claims:

        claim = item.get("claim", "").strip()

        if not claim:
            continue

        normalized_claim = claim.lower()

        if normalized_claim in seen_claims:
            continue

        seen_claims.add(normalized_claim)

        evidence_ids = item.get("evidence_ids", [])

        valid_ids = sorted({
            evidence_id
            for evidence_id in evidence_ids
            if isinstance(evidence_id, int)
            and not isinstance(evidence_id, bool)
            and 1 <= evidence_id <= len(retrieved_chunks)
        })

        evidence_items = [
            retrieved_chunks[evidence_id - 1]
            for evidence_id in valid_ids
        ]

        prepared_claims.append({
            "claim": claim,
            "evidence_ids": valid_ids,
            "evidence": evidence_items
        })

    return prepared_claims


def build_verification_results(prepared_claims, batch_results):
    """Combine claim information with batch verification results."""

    verification_results = []

    for item, result in zip(prepared_claims, batch_results):

        verdict = result["verdict"]

        if not item["evidence"]:
            verdict = "INSUFFICIENT_EVIDENCE"

        verification_results.append({
            "claim": item["claim"],
            "evidence_ids": item["evidence_ids"],
            "evidence": [
                {
                    "filename": evidence["filename"],
                    "page": evidence["page"]
                }
                for evidence in item["evidence"]
            ],
            "verdict": verdict,
            "reason": result["reason"]
        })

    return verification_results


def verify_comparison(comparison, retrieved_chunks):
    """Verify a research comparison using batch verification."""

    prepared_claims = prepare_claims_for_verification(
        comparison,
        retrieved_chunks
    )

    claims_to_verify = [
        {
            "claim": item["claim"],
            "evidence": item["evidence"]
        }
        for item in prepared_claims
    ]

    batch_results = verify_claims_batch(claims_to_verify)

    return build_verification_results(
        prepared_claims,
        batch_results
    )


def verify_report(report, all_evidence):
    """Verify factual claims in a complete research report."""

    # Combine evidence from all research areas.
    retrieved_chunks = []
    seen_evidence = set()

    for evidence_list in all_evidence.values():

        for item in evidence_list:

            identity = (
                item["filename"],
                item["page"],
                item["text"].strip()
            )

            if identity in seen_evidence:
                continue

            seen_evidence.add(identity)
            retrieved_chunks.append(item)

    if not retrieved_chunks:
        return {
            "status": "completed",
            "total_claims": 0,
            "verified_claims": 0,
            "results": [],
            "message": "No retrieved evidence was available for verification."
        }

    # Request 1: Extract report claims.
    prepared_claims = prepare_claims_for_verification(
        report,
        retrieved_chunks
    )

    if not prepared_claims:
        return {
            "status": "completed",
            "total_claims": 0,
            "verified_claims": 0,
            "results": [],
            "message": "No verifiable factual claims were extracted."
        }

    # Request 2: Verify all claims together.
    claims_to_verify = [
        {
            "claim": item["claim"],
            "evidence": item["evidence"]
        }
        for item in prepared_claims
    ]

    batch_results = verify_claims_batch(claims_to_verify)

    verification_results = build_verification_results(
        prepared_claims,
        batch_results
    )

    verified_count = sum(
        1 for result in verification_results
        if result["verdict"] == "SUPPORTED"
    )

    return {
        "status": "completed",
        "total_claims": len(verification_results),
        "verified_claims": verified_count,
        "results": verification_results
    }
