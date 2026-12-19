from helixcommerce.agents.customer_support import (
    customer_support_agent
)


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