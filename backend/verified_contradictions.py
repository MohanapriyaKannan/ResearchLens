
from backend.contradiction_detector import detect_contradictions
from backend.verifier import verify_claim
from backend.relationship_verifier import verify_relationship


def verify_detected_contradictions(question, retrieved_chunks):

    analysis = detect_contradictions(
        question,
        retrieved_chunks
    )

    verified_results = []

    for comparison in analysis.get("comparisons", []):

        finding_a = comparison["finding_a"]
        finding_b = comparison["finding_b"]

        evidence_a = []
        evidence_b = []

        # Collect evidence for Finding A
        for evidence_id in finding_a.get("evidence_ids", []):

            if isinstance(evidence_id, int) and 1 <= evidence_id <= len(retrieved_chunks):

                evidence_a.append(
                    retrieved_chunks[evidence_id - 1]
                )

        # Collect evidence for Finding B
        for evidence_id in finding_b.get("evidence_ids", []):

            if isinstance(evidence_id, int) and 1 <= evidence_id <= len(retrieved_chunks):

                evidence_b.append(
                    retrieved_chunks[evidence_id - 1]
                )

        # Verify both findings independently
        if not evidence_a or not evidence_b:

            verdict_a = {
                "verdict": "INSUFFICIENT_EVIDENCE",
                "reason": "No valid evidence found for Finding A."
            }

            verdict_b = {
                "verdict": "INSUFFICIENT_EVIDENCE",
                "reason": "No valid evidence found for Finding B."
            }

        else:

            verdict_a = verify_claim(
                finding_a["claim"],
                evidence_a
            )

            verdict_b = verify_claim(
                finding_b["claim"],
                evidence_b
            )

        # Check whether the original comparison is justified
        comparison_for_verification = {
            "topic": comparison["topic"],
            "finding_a": {
                **finding_a,
                "verification": verdict_a
            },
            "finding_b": {
                **finding_b,
                "verification": verdict_b
            },
            "original_classification": comparison["classification"],
            "reason": comparison["reason"],
            "context_differences": comparison["context_differences"]
        }

        if (
            verdict_a.get("verdict") != "SUPPORTED"
            or verdict_b.get("verdict") != "SUPPORTED"
        ):

            relationship = {
                "verified_classification": "INSUFFICIENT_EVIDENCE",
                "relationship_verified": False,
                "reason": "At least one finding was not fully supported by its source evidence.",
                "comparison_basis": "The relationship cannot be reliably evaluated.",
                "missing_information": []
            }

        else:

            relationship = verify_relationship(
                comparison_for_verification
            )

        verified_results.append({

            "topic": comparison["topic"],

            "finding_a": {
                "claim": finding_a["claim"],
                "document": finding_a["document"],
                "evidence_ids": finding_a["evidence_ids"],
                "verification": verdict_a
            },

            "finding_b": {
                "claim": finding_b["claim"],
                "document": finding_b["document"],
                "evidence_ids": finding_b["evidence_ids"],
                "verification": verdict_b
            },

            "original_classification": comparison["classification"],

            "final_classification": relationship.get(
                "verified_classification",
                "INSUFFICIENT_EVIDENCE"
            ),

            "relationship_verified": relationship.get(
                "relationship_verified",
                False
            ),

            "relationship_reason": relationship.get("reason", ""),

            "comparison_basis": relationship.get("comparison_basis", ""),

            "missing_information": relationship.get(
                "missing_information",
                []
            )

        })

    return {
        "comparisons": verified_results,
        "overall_summary": analysis.get("overall_summary", "")
    }
