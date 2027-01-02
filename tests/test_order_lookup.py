from helixcommerce.agents.customer_support import lookup_customer_order
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import Business, Order


def get_test_db(client):
    return next(client.app.dependency_overrides[get_db]())


def test_order_lookup_returns_actual_status_when_verified(client):
    db = get_test_db(client)
    try:
        db.add(
            Order(
                order_number="ORD-1001",
                customer_name="Ayesha Khan",
                status="shipped",
                total_amount=2500,
                business_id=1,
            )
        )
        db.commit()

        result = lookup_customer_order(
            db, 1, "Track my order ORD-1001 for Ayesha Khan"
        )
        assert result["status"] == "success"
        assert result["order"]["status"] == "shipped"
    finally:
        db.close()


def test_order_lookup_accepts_explicit_customer_name(client):
    db = get_test_db(client)
    try:
        db.add(
            Order(
                order_number="ORD-1002",
                customer_name="Bilal Ahmed",
                status="processing",
                total_amount=4000,
                business_id=1,
            )
        )
        db.commit()

        result = lookup_customer_order(
            db, 1, "Where is ORD-1002?", customer_name="bilal ahmed"
        )
        assert result["status"] == "success"
        assert result["order"]["status"] == "processing"
    finally:
        db.close()


def test_order_lookup_requires_customer_name_verification(client):
    db = get_test_db(client)
    try:
        db.add(
            Order(
                order_number="ORD-1003",
                customer_name="Sana Tariq",
                status="shipped",
                total_amount=3200,
                business_id=1,
            )
        )
        db.commit()

        result = lookup_customer_order(db, 1, "Track my order ORD-1003")
        assert result["status"] == "needs_clarification"
        assert result["requires_verification"] is True
        assert "customer_name" in result["missing"]
    finally:
        db.close()


def test_order_lookup_rejects_wrong_customer_name(client):
    db = get_test_db(client)
    try:
        db.add(
            Order(
                order_number="ORD-1004",
                customer_name="Sana Tariq",
                status="shipped",
                total_amount=3200,
                business_id=1,
            )
        )
        db.commit()

        result = lookup_customer_order(
            db, 1, "Track ORD-1004", customer_name="Wrong Person"
        )
        assert result["status"] == "not_found"
    finally:
        db.close()


def test_order_lookup_requires_order_number(client):
    db = get_test_db(client)
    try:
        result = lookup_customer_order(db, 1, "Where is my order?")
        assert result["status"] == "needs_clarification"
    finally:
        db.close()


def test_order_lookup_returns_not_found(client):
    db = get_test_db(client)
    try:
        result = lookup_customer_order(
            db, 1, "Track my order ORD-9999", customer_name="Nobody"
        )
        assert result["status"] == "not_found"
    finally:
        db.close()


def test_order_lookup_respects_business_isolation(client):
    db = get_test_db(client)
    try:
        business = Business(
            name="Order Isolation Store",
            slug="order-isolation-store",
            industry="Retail",
            description="Test business",
            currency="PKR",
            timezone="Asia/Karachi",
        )
        db.add(business)
        db.commit()
        db.refresh(business)

        db.add(
            Order(
                order_number="ORD-2001",
                customer_name="Another Customer",
                status="delivered",
                total_amount=3000,
                business_id=business.id,
            )
        )
        db.commit()

        result = lookup_customer_order(
            db, 1, "Track my order ORD-2001", customer_name="Another Customer"
        )
        assert result["status"] == "not_found"
    finally:
        db.close()
