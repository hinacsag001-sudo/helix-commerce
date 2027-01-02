from conftest import TestingSessionLocal
from helixcommerce.api.auth import get_current_user
from helixcommerce.api.main import app
from helixcommerce.core.security import hash_password
from helixcommerce.database.models import AgentConfiguration, Business, Product, User


def test_login_returns_role_and_redirect(client):
    db = TestingSessionLocal()
    try:
        db.add(
            User(
                full_name="Platform Admin",
                email="admin@example.com",
                hashed_password=hash_password("Admin1234!"),
                role="admin",
                is_active=True,
                business_id=None,
            )
        )
        db.add(
            User(
                full_name="Store Owner",
                email="owner@example.com",
                hashed_password=hash_password("Owner1234!"),
                role="owner",
                is_active=True,
                business_id=1,
            )
        )
        db.commit()
    finally:
        db.close()

    admin_res = client.post("/auth/login", json={"email": "admin@example.com", "password": "Admin1234!"})
    assert admin_res.status_code == 200
    assert admin_res.json()["role"] == "admin"
    assert admin_res.json()["redirect_to"] == "/admin"

    owner_res = client.post("/auth/login", json={"email": "owner@example.com", "password": "Owner1234!"})
    assert owner_res.status_code == 200
    assert owner_res.json()["role"] == "owner"
    assert owner_res.json()["redirect_to"] == "/dashboard"
    assert owner_res.json()["user"]["business_name"] == "Test Store"


def test_owner_cannot_access_admin_routes(client):
    assert client.get("/admin/overview").status_code == 403
    assert client.get("/admin/businesses").status_code == 403
    assert client.get("/admin/users").status_code == 403


def test_admin_can_create_suspend_and_delete_business(client):
    admin = User(
        id=99,
        full_name="Admin",
        email="root@example.com",
        hashed_password="hash",
        role="admin",
        is_active=True,
        business_id=None,
    )
    app.dependency_overrides[get_current_user] = lambda: admin

    create_res = client.post(
        "/admin/businesses",
        json={
            "name": "Velvet Studio",
            "industry": "Fashion",
            "currency": "PKR",
            "tone": "luxury and concise",
            "owner_full_name": "Sara Ali",
            "owner_email": "sara@velvet.test",
            "owner_password": "Password123!",
        },
    )
    assert create_res.status_code == 201
    biz_id = create_res.json()["business"]["id"]
    biz_slug = create_res.json()["business"]["slug"]
    assert biz_slug == "velvet-studio"

    # Suspend blocks public storefront
    suspend_res = client.put(
        f"/admin/businesses/{biz_id}",
        json={
            "name": "Velvet Studio",
            "industry": "Fashion",
            "currency": "PKR",
            "tone": "luxury and concise",
            "status": "suspended",
        },
    )
    assert suspend_res.status_code == 200
    assert client.get(f"/store/{biz_slug}").status_code == 403

    # Delete removes business cleanly
    del_res = client.delete(f"/admin/businesses/{biz_id}")
    assert del_res.status_code == 200
    assert client.get(f"/store/{biz_slug}").status_code == 404


def test_cross_tenant_product_isolation(client):
    db = TestingSessionLocal()
    try:
        other = Business(name="Other Store", slug="other-store", industry="Tech", status="active")
        db.add(other)
        db.flush()
        other_product = Product(
            name="Secret Product",
            price=9999,
            stock_quantity=5,
            business_id=other.id,
        )
        db.add(other_product)
        db.commit()
        other_pid = other_product.id
    finally:
        db.close()

    # Owner of business 1 cannot read or delete business 2's product
    assert client.get(f"/products/{other_pid}").status_code == 404
    assert client.delete(f"/products/{other_pid}").status_code == 404
    assert all(p["name"] != "Secret Product" for p in client.get("/products/").json()["products"])


def test_sales_endpoint_respects_disabled_agent(client):
    db = TestingSessionLocal()
    try:
        db.add(AgentConfiguration(business_id=1, agent_name="sales", enabled=False))
        db.commit()
    finally:
        db.close()

    res = client.post("/sales/recommendations", json={"customer_query": "handbag price"})
    assert res.status_code == 200
    assert res.json()["status"] == "unavailable"


def test_sales_response_includes_grounded_answer(client):
    res = client.post("/store/1/chat", json={"query": "What is the price of handbag?"})
    assert res.status_code == 200
    resp = res.json()["response"]
    assert resp["status"] == "success"
    assert resp["agent"] == "sales"
    assert "Test Store" in resp["answer"]
    assert "Test Handbag" in resp["answer"]
    assert resp["generation_mode"] == "deterministic"
    assert len(resp["products"]) == 1


def test_merchant_orders_crud_and_isolation(client):
    created = client.post(
        "/orders/",
        json={
            "order_number": "ORD-7001",
            "customer_name": "Hina Ali",
            "status": "processing",
            "total_amount": 3500,
        },
    )
    assert created.status_code == 201
    oid = created.json()["order"]["id"]

    updated = client.patch(f"/orders/{oid}", json={"status": "shipped"})
    assert updated.status_code == 200
    assert updated.json()["order"]["status"] == "shipped"

    listing = client.get("/orders/")
    assert listing.status_code == 200
    assert listing.json()["total_orders"] == 1

    deleted = client.delete(f"/orders/{oid}")
    assert deleted.status_code == 200
