def evaluate_confidence(
    rrf_score: float,
    semantic_similarity: float | None = None,
):
    """
    Evaluate hybrid retrieval evidence and determine response confidence.

    Combines semantic similarity thresholds with dual-channel RRF consensus:
    when both keyword and semantic search agree (rrf_score >= 0.03), a
    moderate semantic score (>= 0.45) is accepted as high confidence.
    """
    if rrf_score <= 0:
        return {
            "level": "none",
            "reason": "No meaningful retrieval evidence found.",
        }

    if semantic_similarity is None:
        return {
            "level": "low",
            "reason": "Semantic similarity evidence is unavailable.",
        }

    if not -1.0 <= semantic_similarity <= 1.0:
        return {
            "level": "none",
            "reason": "Invalid semantic similarity score.",
        }

    if semantic_similarity >= 0.70 or (rrf_score >= 0.03 and semantic_similarity >= 0.40):
        return {
            "level": "high",
            "reason": "Strong retrieval evidence found.",
        }

    if semantic_similarity >= 0.40:
        return {
            "level": "low",
            "reason": "Moderate semantic similarity found.",
        }

    return {
        "level": "none",
        "reason": "Weak semantic similarity found.",
    }
