from conftest import TestingSessionLocal
from helixcommerce.database.models import Order
def test_get_storefront(client):
    response = client.get("/store/1")

    assert response.status_code == 200

    data = response.json()

    assert data["business"]["id"] == 1
    assert data["business"]["name"] == "Test Store"
    assert data["total_products"] == 1
    assert data["products"][0]["name"] == "Test Handbag"


def test_get_nonexistent_storefront(client):
    response = client.get("/store/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Store not found."


def test_storefront_product_business_isolation(client):
    response = client.get("/store/1")

    assert response.status_code == 200

    products = response.json()["products"]

    for product in products:
        assert product["name"] == "Test Handbag"

def test_customer_chat_success(client, monkeypatch):
    from helixcommerce.api import storefront

    captured = {}

    def mock_customer_support_agent(**kwargs):
        captured.update(kwargs)
        return {
            "status": "success",
            "intent": "return",
            "confidence": "high",
            "answer": "Customers can return eligible products within 7 days.",
            "sources": [{"document_id": 1, "title": "Return Policy"}]
        }

    def mock_handle_request(db, business_id, customer_query):
        return {
            "status": "success",
            "agent": "support",
            "result": mock_customer_support_agent(
                db=db,
                business_id=business_id,
                customer_query=customer_query
            )
        }

    monkeypatch.setattr(
        storefront.orchestrator,
  "handle_request",
        mock_handle_request
    )
    response = client.post(
        "/store/1/chat",
        json={"query": "What is your return policy?"}
    )

    assert response.status_code == 200
    assert response.json()["store_name"] == "Test Store"
    assert response.json()["response"]["status"] == "success"
    assert captured["business_id"] == 1
    assert captured["customer_query"] == "What is your return policy?"


def test_customer_chat_nonexistent_store(client, monkeypatch):
    from helixcommerce.api import storefront

    def mock_customer_support_agent(**kwargs):
        raise AssertionError("Agent should not run for an invalid store")

    monkeypatch.setattr(
        storefront,
        "customer_support_agent",
        mock_customer_support_agent
    )

    response = client.post(
        "/store/999/chat",
        json={"query": "What is your return policy?"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Store not found."


def test_customer_chat_empty_query(client):
    response = client.post(
        "/store/1/chat",
        json={"query": ""}
    )

    assert response.status_code == 422

def test_customer_storefront_page(client):
    response = client.get("/shop")

    assert response.status_code == 200
    assert '<div id="root"></div>' in response.text
    assert "/shop/assets/" in response.text
    assert "HelixCommerce Store" in response.text

def test_customer_chat_order_tracking(client):
    db = TestingSessionLocal()

    try:
        order = Order(
            order_number="ORD-4001",
            customer_name="Storefront Customer",
            status="shipped",
            total_amount=5000,
            business_id=1,
        )

        db.add(order)
        db.commit()

    finally:
        db.close()

    response = client.post(
        "/store/1/chat",
        json={"query": "Track my order ORD-4001"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["response"]["status"] == "success"
    assert data["response"]["agent"] == "support"
    assert data["response"]["order"]["order_number"] == "ORD-4001"
    assert data["response"]["order"]["status"] == "shipped"

