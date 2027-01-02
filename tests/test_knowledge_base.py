from helixcommerce.api.main import app
from helixcommerce.api.auth import get_current_user
from helixcommerce.api.main import app
from helixcommerce.api.auth import get_current_user
from helixcommerce.database.models import User
def test_create_knowledge_document(client):
    response = client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "Policy"
        }
    )

    assert response.status_code == 201

    data = response.json()

    assert data["title"] == "Return Policy"
    assert data["category"] == "Policy"
    assert data["business_id"] == 1
def test_get_knowledge_documents(client):
    client.post(
        "/knowledge-base/",
        json={
            "title": "Shipping Policy",
            "content": "Delivery takes 3 to 5 working days.",
            "category": "Policy"
        }
    )

    response = client.get("/knowledge-base/")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Shipping Policy"
def test_get_knowledge_document_by_id(client):
    create_response = client.post(
        "/knowledge-base/",
        json={
            "title": "Refund Policy",
            "content": "Refunds are processed within 5 working days.",
            "category": "Policy"
        }
    )

    document_id = create_response.json()["id"]

    response = client.get(f"/knowledge-base/{document_id}")

    assert response.status_code == 200
    assert response.json()["id"] == document_id
    assert response.json()["title"] == "Refund Policy"
def test_update_knowledge_document(client):
    create_response = client.post(
        "/knowledge-base/",
        json={
            "title": "Old Return Policy",
            "content": "Returns allowed within 7 days.",
            "category": "Policy"
        }
    )

    document_id = create_response.json()["id"]

    response = client.put(
        f"/knowledge-base/{document_id}",
        json={
            "title": "Updated Return Policy",
            "content": "Returns allowed within 14 days.",
            "category": "Policy"
        }
    )

    assert response.status_code == 200
    assert response.json()["document"]["title"] == "Updated Return Policy"
def test_delete_knowledge_document(client):
    create_response = client.post(
        "/knowledge-base/",
        json={
            "title": "Temporary FAQ",
            "content": "This document will be deleted.",
            "category": "FAQ"
        }
    )

    document_id = create_response.json()["id"]

    response = client.delete(
        f"/knowledge-base/{document_id}"
    )

    assert response.status_code == 200
    assert response.json()["deleted_document_id"] == document_id

    get_response = client.get(
        f"/knowledge-base/{document_id}"
    )

    assert get_response.status_code == 404
def test_get_nonexistent_knowledge_document(client):
    response = client.get("/knowledge-base/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Knowledge document not found!"
def test_business_cannot_access_another_business_document(client):
    create_response = client.post(
        "/knowledge-base/",
        json={
            "title": "Private Return Policy",
            "content": "This policy belongs to Business 1.",
            "category": "Policy"
        }
    )

    document_id = create_response.json()["id"]

    from conftest import TestingSessionLocal
    from helixcommerce.database.models import Business

    db = TestingSessionLocal()
    try:
        other_biz = Business(
            id=2,
            name="Other Store",
            slug="other-store",
            industry="Retail",
            status="active",
        )
        db.add(other_biz)
        db.commit()
    finally:
        db.close()

    other_user = User(
        id=2,
        full_name="Other User",
        email="other@example.com",
        hashed_password="test-hash",
        role="owner",
        business_id=2
    )

    app.dependency_overrides[get_current_user] = lambda: other_user

    response = client.get(f"/knowledge-base/{document_id}")

    assert response.status_code == 404
    assert response.json()["detail"] == "Knowledge document not found!"
def test_search_knowledge_documents(client):
    client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "Policy"
        }
    )

    response = client.post(
        "/knowledge-base/search",
        json={
            "query": "What is the return policy?",
            "limit": 5
        }
    )

    assert response.status_code == 200

    results = response.json()

    assert len(results) > 0
    assert results[0]["title"] == "Return Policy"
def test_search_knowledge_respects_business_id(client):
    client.post(
        "/knowledge-base/",
        json={
            "title": "Return Policy",
            "content": "Customers can return products within 7 days.",
            "category": "Policy"
        }
    )
    app.dependency_overrides.pop(get_current_user, None)

    response = client.post(
        "/auth/register",
        json={
            "full_name": "Another User",
            "email": "another@example.com",
            "password": "StrongPassword123",
            "business_name": "Another Business",
            "industry": "Fashion"
        }
    )

    assert response.status_code == 201

    login_response = client.post(
        "/auth/login",
        json={
            "email": "another@example.com",
            "password": "StrongPassword123"
        }
    )

    assert login_response.status_code == 200

    token = login_response.json()["access_token"]

    search_response = client.post(
        "/knowledge-base/search",
        json={
            "query": "What is the return policy?",
            "limit": 5
        },
        headers={
            "Authorization": f"Bearer {token}"
        }
    )

    assert search_response.status_code == 200
    assert search_response.json() == []