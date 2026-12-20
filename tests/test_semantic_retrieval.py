
import pytest
from helixcommerce.services import semantic_retrieval

from conftest import TestingSessionLocal
from helixcommerce.services.semantic_retrieval import (
    retrieve_semantic_knowledge,
    retrieve_semantic_knowledge_with_scores
)


def test_retrieve_semantically_relevant_knowledge(client):
    client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "Policy"
        }
    )

    client.post(
        "/knowledge-base/",
        json={
            "title": "Shipping Policy",
            "content": "Orders are delivered within 3 to 5 business days.",
            "category": "Shipping"
        }
    )

    db = TestingSessionLocal()

    try:
        results = retrieve_semantic_knowledge(
            db=db,
            business_id=1,
            query="How many days do I have to send an item back?"
        )

        assert len(results) > 0
        assert results[0].title == "Return Policy"

    finally:
        db.close()


def test_semantic_retrieval_respects_business_id(client):
    client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "Policy"
        }
    )

    db = TestingSessionLocal()

    try:
        results = retrieve_semantic_knowledge(
            db=db,
            business_id=999,
            query="What is the return policy?"
        )

        assert results == []

    finally:
        db.close()


def test_semantic_retrieval_with_empty_query(client):
    db = TestingSessionLocal()

    try:
        results = retrieve_semantic_knowledge(
            db=db,
            business_id=1,
            query="   "
        )

        assert results == []

    finally:
        db.close()


def test_semantic_retrieval_with_invalid_limit(client):
    db = TestingSessionLocal()

    try:
        results = retrieve_semantic_knowledge(
            db=db,
            business_id=1,
            query="Return policy",
            limit=0
        )

        assert results == []

    finally:
        db.close()
def test_semantic_retrieval_generates_only_query_embedding(
    client,
    monkeypatch
):
    client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "Policy"
        }
    )

    client.post(
        "/knowledge-base/",
        json={
            "title": "Shipping Policy",
            "content": "Orders are delivered within 3 to 5 days.",
            "category": "Shipping"
        }
    )

    embedding_calls = []

    def fake_generate_embedding(text):
        embedding_calls.append(text)
        return [0.0] * 384

    monkeypatch.setattr(
        semantic_retrieval,
        "generate_embedding",
        fake_generate_embedding
    )

    db = TestingSessionLocal()

    try:
        results = retrieve_semantic_knowledge(
            db=db,
            business_id=1,
            query="What is the return policy?"
        )

        assert len(results) == 2
        assert len(embedding_calls) == 1
        assert embedding_calls[0] == "What is the return policy?"

    finally:
        db.close()
def test_semantic_retrieval_returns_similarity_scores(client):
    client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "Policy"
        }
    )

    db = TestingSessionLocal()

    try:
        results = retrieve_semantic_knowledge_with_scores(
            db=db,
            business_id=1,
            query="What is the return policy?"
        )

        assert len(results) > 0

        document, similarity = results[0]

        assert document.title == "Return Policy"
        assert isinstance(similarity, float)
        assert -1.0 <= similarity <= 1.0

    finally:
        db.close()