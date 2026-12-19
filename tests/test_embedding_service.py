
import pytest

from helixcommerce.services.embedding_service import generate_embedding


def test_generate_embedding_returns_384_dimensions():
    embedding = generate_embedding(
        "Customers can return products within 7 days."
    )

    assert embedding.shape == (384,)


def test_generate_embedding_is_normalized():
    embedding = generate_embedding(
        "Customers can return products within 7 days."
    )

    norm = float((embedding ** 2).sum() ** 0.5)

    assert abs(norm - 1.0) < 1e-5


def test_generate_embedding_rejects_empty_text():
    with pytest.raises(ValueError, match="Text cannot be empty!"):
        generate_embedding("   ")