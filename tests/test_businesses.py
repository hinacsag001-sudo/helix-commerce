def test_update_business(client):
    response = client.put(
        "/businesses/1",
        json={
            "name": "Updated Fashion Store",
            "industry": "Fashion & Apparel",
            "description": "Updated business",
            "currency": "PKR",
            "timezone": "Asia/Karachi",
            "website": "https://example.com"
        }
    )

    assert response.status_code == 200
    assert response.json()["business"]["name"] == "Updated Fashion Store"


def test_delete_business(client):
    response = client.delete("/businesses/1")

    assert response.status_code == 200
    assert response.json()["deleted_business_id"] == 1

def test_get_nonexistent_business(client):
    response = client.get("/businesses/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Business not found!"


def test_get_businesses(client):
    response = client.get("/businesses/")

    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert response.json()["name"] == "Test Store"


def test_get_business_by_id(client):
    response = client.get("/businesses/1")

    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert response.json()["name"] == "Test Store"