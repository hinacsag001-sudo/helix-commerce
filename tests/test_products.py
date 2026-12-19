
def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["project"] == "HelixCommerce"


def test_create_product(client):
    response = client.post(
        "/products/",
        json={
            "name": "Test Handbag",
            "description": "Automated test product",
            "price": 2000,
            "stock_quantity": 10,
            "category": "Accessories"
        }
    )

    assert response.status_code == 200
    assert response.json()["product"]["name"] == "Test Handbag"


def test_get_products(client):
    response = client.get("/products/")

    assert response.status_code == 200
    assert "products" in response.json()
    assert response.json()["total_products"] >= 1


def test_get_product_by_id(client):
    response = client.get("/products/1")

    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert "name" in response.json()


def test_update_product(client):
    response = client.put(
        "/products/1",
        json={
            "name": "Updated Test Handbag",
            "description": "Updated description",
            "price": 2500,
            "stock_quantity": 15,
            "category": "Accessories"
        }
    )

    assert response.status_code == 200
    assert response.json()["product"]["name"] == "Updated Test Handbag"
    assert response.json()["product"]["price"] == 2500


def test_delete_product(client):
    response = client.delete("/products/1")

    assert response.status_code == 200
    assert response.json()["message"] == "Product deleted successfully!"
    assert response.json()["deleted_product_id"] == 1


def test_get_nonexistent_product(client):
    response = client.get("/products/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found!"
