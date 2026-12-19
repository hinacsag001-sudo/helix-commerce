from helixcommerce.agents.customer_support import (
    customer_support_agent
)
from conftest import TestingSessionLocal


def test_customer_support_empty_query():
    result = customer_support_agent(
        db=None,
        business_id=1,
        customer_query=""
    )

    assert result["status"] == "error"
    assert result["answer"] is None
    assert result["sources"] == []


def test_customer_support_no_relevant_knowledge(monkeypatch):

    def mock_retrieval(**kwargs):
        return []

    monkeypatch.setattr(
        "helixcommerce.agents.customer_support.retrieve_hybrid_knowledge",
        mock_retrieval
    )

    result = customer_support_agent(
        db=None,
        business_id=1,
        customer_query="What are your shipping charges?"
    )

    assert result["status"] == "not_found"
    assert result["intent"] == "shipping"
    assert result["answer"] is not None
    assert result["sources"] == []


def test_customer_support_with_relevant_knowledge(monkeypatch):

    class MockDocument:
        def __init__(self, id, title, content):
            self.id = id
            self.title = title
            self.content = content

    mock_documents = [
        MockDocument(
            id=1,
            title="Return Policy",
            content="Customers can return products within 7 days."
        )
    ]

    def mock_retrieval(**kwargs):
        return mock_documents

    monkeypatch.setattr(
        "helixcommerce.agents.customer_support.retrieve_hybrid_knowledge",
        mock_retrieval
    )

    result = customer_support_agent(
        db=None,
        business_id=1,
        customer_query="What is your return policy?"
    )

    assert result["status"] == "success"
    assert result["intent"] == "return"
    assert "7 days" in result["answer"]
    assert result["sources"][0]["document_id"] == 1
    assert result["sources"][0]["title"] == "Return Policy"
def test_customer_support_routes_by_intent(client, monkeypatch):
    from helixcommerce.agents import customer_support

    captured = {}

    def mock_retrieve(**kwargs):
        captured.update(kwargs)
        return []

    monkeypatch.setattr(
        customer_support,
        "retrieve_hybrid_knowledge",
        mock_retrieve
    )

    db = TestingSessionLocal()

    try:
        customer_support.customer_support_agent(
            db=db,
            business_id=1,
            customer_query="What are your shipping charges?"
        )

        assert captured["category"] == "shipping"

    finally:
        db.close()
def test_customer_support_fallback_to_all_categories(monkeypatch):
    from helixcommerce.agents import customer_support

    retrieval_calls = []

    def mock_retrieve(**kwargs):
        retrieval_calls.append(kwargs)
        return []

    monkeypatch.setattr(
        customer_support,
        "retrieve_hybrid_knowledge",
        mock_retrieve
    )

    db = TestingSessionLocal()

    try:
        customer_support.customer_support_agent(
            db=db,
            business_id=1,
            customer_query="What are your shipping charges?"
        )

        # First call should use shipping category
        assert retrieval_calls[0]["category"] == "shipping"

        # Second call should search all categories
        assert len(retrieval_calls) == 2
        assert "category" not in retrieval_calls[1]

    finally:
        db.close()