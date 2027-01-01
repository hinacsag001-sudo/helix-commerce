
import pytest
from helixcommerce.database.models import Product, Business, User

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from fastapi.testclient import TestClient

from helixcommerce.api.main import app
from helixcommerce.database.connection import Base
from helixcommerce.database.dependencies import get_db

from helixcommerce.api.auth import get_current_user
from helixcommerce.database.models import Order
from helixcommerce.agents.registry import AgentRegistry
from helixcommerce.agents.orchestrator import AgentOrchestrator


# Separate in-memory test database
test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
    expire_on_commit=False
)


# Override database dependency
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def client():
    Base.metadata.create_all(bind=test_engine)
    db = TestingSessionLocal()
    sample_business = Business(
        name="Test Store",
        industry="E-commerce"
    )

    db.add(sample_business)
    db.commit()
    db.refresh(sample_business)

    sample_user = User(
        full_name="Test User",
        email="test@example.com",
        hashed_password="test-hash",
        role="owner",
        business_id=sample_business.id
    )

    db.add(sample_user)
    db.commit()
    db.refresh(sample_user)

    sample_product = Product(
        name="Test Handbag",
        description="Sample product for testing",
        price=2000,
        stock_quantity=10,
        category="Accessories",
        business_id = sample_business.id
    )

    db.add(sample_product)
    db.commit()
    db.close()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: sample_user


    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)

def test_customer_support_order_tracking_through_orchestrator(client):
    db = TestingSessionLocal()

    try:
        order = Order(
            order_number="ORD-3001",
            customer_name="Integration Customer",
            status="shipped",
            total_amount=4500,
            business_id=1,
        )
        db.add(order)
        db.commit()

        registry = AgentRegistry()
        registry.register_agent(
            "support",
            customer_support_agent
        )

        orchestrator = AgentOrchestrator(registry)

        result = orchestrator.handle_request(
            db=db,
            business_id=1,
            customer_query="Track my order ORD-3001"
        )

        assert result["status"] == "success"
        assert result["agent"] == "support"
        assert result["intent"] == "order_tracking"

        actual_result = result["result"]

        assert actual_result["status"] == "success"
        assert actual_result["order"]["order_number"] == "ORD-3001"
        assert actual_result["order"]["status"] == "shipped"

    finally:
        db.close()

def test_customer_support_order_tracking_without_number(client):
    db = TestingSessionLocal()

    try:
        result = customer_support_agent(
            db=db,
            business_id=1,
            customer_query="Where is my order?"
        )

        assert result["status"] == "needs_clarification"
        assert "order number" in result["answer"].lower()

    finally:
        db.close()