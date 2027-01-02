import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from helixcommerce.api.auth import get_current_user
from helixcommerce.api.main import app
from helixcommerce.database.connection import Base
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import Business, Product, User


test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine,
    expire_on_commit=False,
)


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
        slug="test-store",
        industry="E-commerce",
        status="active",
        tone="friendly and concise",
    )
    db.add(sample_business)
    db.commit()
    db.refresh(sample_business)

    sample_user = User(
        full_name="Test User",
        email="test@example.com",
        hashed_password="test-hash",
        role="owner",
        is_active=True,
        business_id=sample_business.id,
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
        business_id=sample_business.id,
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
