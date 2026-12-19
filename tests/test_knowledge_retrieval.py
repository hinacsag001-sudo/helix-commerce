
from helixcommerce.services.knowledge_retrieval import retrieve_knowledge
from conftest import TestingSessionLocal


def test_retrieve_relevant_knowledge(client):
    db = TestingSessionLocal()

    try:
        client.post(
            "/knowledge-base/",
            json={
                "title": "Return Policy",
                "content": "Customers can return products within 7 days.",
                "category": "Policy"
            }
        )

        results = retrieve_knowledge(
            db=db,
            business_id=1,
            query="Can I return my product?",
            limit=5
        )

        assert len(results) == 1
        assert results[0].title == "Return Policy"

    finally:
        db.close()


def test_retrieval_respects_business_id(client):
    db = TestingSessionLocal()

    try:
        client.post(
            "/knowledge-base/",
            json={
                "title": "Private Shipping Policy",
                "content": "Delivery takes 3 to 5 working days.",
                "category": "Policy"
            }
        )

        results = retrieve_knowledge(
            db=db,
            business_id=2,
            query="shipping delivery policy",
            limit=5
        )

        assert len(results) == 0

    finally:
        db.close()


def test_retrieval_with_empty_query(client):
    db = TestingSessionLocal()

    try:
        results = retrieve_knowledge(
            db=db,
            business_id=1,
            query="",
            limit=5
        )

        assert results == []

    finally:
        db.close()


def test_retrieval_with_invalid_limit(client):
    db = TestingSessionLocal()

    try:
        results = retrieve_knowledge(
            db=db,
            business_id=1,
            query="return policy",
            limit=0
        )

        assert results == []

    finally:
        db.close()
