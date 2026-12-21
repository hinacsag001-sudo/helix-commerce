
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

    monkeypatch.setattr(
        storefront,
        "customer_support_agent",
        mock_customer_support_agent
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
    assert "AI Customer Support" in response.text
    assert "Our Products" in response.text
