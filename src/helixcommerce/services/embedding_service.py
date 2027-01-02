"""Lazy-loaded sentence-transformer embedding service."""
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

_model: SentenceTransformer | None = None


def get_embedding_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def generate_embedding(text: str):
    if not text or not text.strip():
        raise ValueError("Text cannot be empty!")

    embedding = get_embedding_model().encode(
        text,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )
    return embedding
