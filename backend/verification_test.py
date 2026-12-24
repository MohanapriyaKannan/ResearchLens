
from backend.verifier import verify_evidence
from backend.vector_store import close_database


try:

    evidence = {
        "filename": "researchlens_sample_paper.pdf",
        "page": 1,
        "text": """
        An embedding model converts text into numerical
        vectors. Similarity search retrieves passages
        with vectors close to the query vector.
        """
    }

    test_claims = [

        "Embedding models convert text into numerical vectors.",

        "Embedding models convert text into numerical vectors "
        "and always improve retrieval accuracy.",

        "Embedding models are used to train neural networks.",

        "Embedding models do not convert text into numerical vectors."

    ]

    for i, claim in enumerate(test_claims):

        print("\n" + "=" * 60)
        print(f"TEST CASE {i + 1}")
        print("=" * 60)

        print("\nCLAIM:")
        print(claim)

        result = verify_evidence(claim, evidence)

        print("\nVERIFICATION RESULT:")
        print(result)

finally:
    close_database()
