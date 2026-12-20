
from helixcommerce.services.confidence_handler import (
    evaluate_confidence
)


def test_high_confidence():
    result = evaluate_confidence(
        rrf_score=0.03,
        semantic_similarity=0.85
    )

    assert result["level"] == "high"


def test_low_confidence():
    result = evaluate_confidence(
        rrf_score=0.02,
        semantic_similarity=0.55
    )

    assert result["level"] == "low"


def test_no_confidence():
    result = evaluate_confidence(
        rrf_score=0.01,
        semantic_similarity=0.20
    )

    assert result["level"] == "none"


def test_missing_semantic_similarity():
    result = evaluate_confidence(
        rrf_score=0.02,
        semantic_similarity=None
    )

    assert result["level"] == "low"


def test_invalid_semantic_similarity():
    result = evaluate_confidence(
        rrf_score=0.02,
        semantic_similarity=1.5
    )

    assert result["level"] == "none"


def test_zero_rrf_score():
    result = evaluate_confidence(
        rrf_score=0.0,
        semantic_similarity=0.85
    )

    assert result["level"] == "none"
