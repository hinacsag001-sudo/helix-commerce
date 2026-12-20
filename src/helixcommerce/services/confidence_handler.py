
def evaluate_confidence(
    rrf_score: float,
    semantic_similarity: float = None
):
    """
    Evaluate retrieval evidence and determine response confidence.
    """

    # Step 1: Validate RRF score
    if rrf_score <= 0:
        return {
            "level": "none",
            "reason": "No meaningful retrieval evidence found."
        }

    # Step 2: Check semantic similarity availability
    if semantic_similarity is None:
        return {
            "level": "low",
            "reason": "Semantic similarity evidence is unavailable."
        }

    # Step 3: Validate similarity range
    if not -1.0 <= semantic_similarity <= 1.0:
        return {
            "level": "none",
            "reason": "Invalid semantic similarity score."
        }

    # Step 4: Temporary confidence classification
    if semantic_similarity >= 0.70:
        return {
            "level": "high",
            "reason": "Strong semantic similarity found."
        }

    elif semantic_similarity >= 0.40:
        return {
            "level": "low",
            "reason": "Moderate semantic similarity found."
        }

    return {
        "level": "none",
        "reason": "Weak semantic similarity found."
    }
