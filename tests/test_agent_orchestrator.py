import pytest

from helixcommerce.agents.registry import AgentRegistry
from helixcommerce.agents.orchestrator import AgentOrchestrator


def sample_support_agent(db, business_id, customer_query):
    return {
        "status": "success",
        "answer": "Support response received."
    }


def create_orchestrator():
    registry = AgentRegistry()
    registry.register_agent("support", sample_support_agent)

    return AgentOrchestrator(registry)


def test_routes_order_tracking_to_support():
    orchestrator = create_orchestrator()

    result = orchestrator.handle_request(
        db=None,
        business_id=1,
        customer_query="Where is my order?"
    )

    assert result["status"] == "success"
    assert result["intent"] == "order_tracking"
    assert result["agent"] == "support"


def test_routes_refund_to_support():
    orchestrator = create_orchestrator()

    result = orchestrator.handle_request(
        db=None,
        business_id=1,
        customer_query="I want a refund."
    )

    assert result["agent"] == "support"
    assert result["intent"] == "refund"


def test_disabled_agent_returns_unavailable():
    registry = AgentRegistry()
    registry.register_agent(
        "support",
        sample_support_agent,
        enabled=False
    )

    orchestrator = AgentOrchestrator(registry)

    result = orchestrator.handle_request(
        db=None,
        business_id=1,
        customer_query="Where is my order?"
    )

    assert result["status"] == "unavailable"


def test_unregistered_sales_agent_returns_unavailable():
    orchestrator = create_orchestrator()

    result = orchestrator.handle_request(
        db=None,
        business_id=1,
        customer_query="Tell me about this product."
    )

    assert result["status"] == "unavailable"
    assert result["agent"] == "sales"


def test_empty_query_returns_error():
    orchestrator = create_orchestrator()

    result = orchestrator.handle_request(
        db=None,
        business_id=1,
        customer_query=""
    )

    assert result["status"] == "error"


def test_unknown_intent_routes_to_support():
    orchestrator = create_orchestrator()

    result = orchestrator.handle_request(
        db=None,
        business_id=1,
        customer_query="Something completely unrelated."
    )

    assert result["agent"] == "support"