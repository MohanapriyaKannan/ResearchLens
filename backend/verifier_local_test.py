
from backend.verifier import (
    prepare_claims_for_verification,
    build_verification_results
)


# Sample research evidence
sample_evidence = [
    {
        "filename": "paper_one.pdf",
        "page": 3,
        "text": "RAG combines information retrieval with language generation."
    },
    {
        "filename": "paper_two.pdf",
        "page": 5,
        "text": "Retrieving external documents can help reduce hallucinations."
    }
]


# Simulate extracted claims
sample_claims = [
    {
        "claim": "RAG combines retrieval and language generation.",
        "evidence_ids": [1]
    },
    {
        "claim": "External document retrieval can help reduce hallucinations.",
        "evidence_ids": [2]
    },
    {
        "claim": "RAG always eliminates hallucinations.",
        "evidence_ids": []
    }
]


# Temporarily replace the extraction function
import backend.verifier as verifier

verifier.extract_claims = lambda content, evidence: sample_claims


# Prepare claims
prepared_claims = prepare_claims_for_verification(
    "Sample research report",
    sample_evidence
)


# Simulate Gemini batch verification results
simulated_results = [
    {
        "verdict": "SUPPORTED",
        "reason": "The first passage directly supports this claim."
    },
    {
        "verdict": "SUPPORTED",
        "reason": "The second passage supports this claim."
    },
    {
        "verdict": "UNSUPPORTED",
        "reason": "No evidence was provided to establish this claim."
    }
]


# Build final verification output
final_results = build_verification_results(
    prepared_claims,
    simulated_results
)


print("\n========== LOCAL VERIFICATION TEST ==========\n")

for index, result in enumerate(final_results, 1):

    print(f"Claim {index}: {result['claim']}")
    print(f"Verdict: {result['verdict']}")
    print(f"Reason: {result['reason']}")
    print(f"Evidence: {result['evidence']}")
    print("-" * 60)


supported_count = sum(
    1 for item in final_results
    if item["verdict"] == "SUPPORTED"
)

print("\nTotal claims:", len(final_results))
print("Supported claims:", supported_count)
print("Local test completed!")
