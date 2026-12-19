from conftest import TestingSessionLocal

from helixcommerce.services.hybrid_retrieval import (
    retrieve_hybrid_knowledge
)
def test_hybrid_retrieval_finds_relevant_knowledge(client):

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
        results = retrieve_hybrid_knowledge(
            db=db,
            business_id=1,
            query="What is the return policy?",
            limit=5
        )

        assert len(results) > 0
        assert results[0].title == "Return Policy"

    finally:
        db.close()
def test_hybrid_retrieval_respects_business_id(client):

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
        results = retrieve_hybrid_knowledge(
            db=db,
            business_id=999,
            query="What is the return policy?"
        )

        assert results == []

    finally:
        db.close()
def test_hybrid_retrieval_with_empty_query(client):

    db = TestingSessionLocal()

    try:
        results = retrieve_hybrid_knowledge(
            db=db,
            business_id=1,
            query="   "
        )

        assert results == []

    finally:
        db.close()

def test_hybrid_retrieval_with_invalid_limit(client):
    db = TestingSessionLocal()

    try:
        results = retrieve_hybrid_knowledge(
            db=db,
            business_id=1,
            query="Return policy",
            limit=0
        )

        assert results == []

    finally:
        db.close()