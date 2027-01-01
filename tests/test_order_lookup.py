
from helixcommerce.agents.customer_support import lookup_customer_order
from helixcommerce.database.models import Business, Order
from helixcommerce.database.dependencies import get_db


def get_test_db(client):
    return next(client.app.dependency_overrides[get_db]())


def test_order_lookup_returns_actual_status(client):
    db = get_test_db(client)
    try:
        order = Order(
            order_number="ORD-1001",
            customer_name="Test Customer",
            status="shipped",
            total_amount=2500,
            business_id=1,
        )
        db.add(order)
        db.commit()

        result = lookup_customer_order(
            db, 1, "Track my order ORD-1001"
        )

        assert result["status"] == "success"
        assert result["order"]["status"] == "shipped"
    finally:
        db.close()


def test_order_lookup_requires_order_number(client):
    db = get_test_db(client)
    try:
        result = lookup_customer_order(
            db, 1, "Where is my order?"
        )

        assert result["status"] == "needs_clarification"
    finally:
        db.close()


def test_order_lookup_returns_not_found(client):
    db = get_test_db(client)
    try:
        result = lookup_customer_order(
            db, 1, "Track my order ORD-9999"
        )

        assert result["status"] == "not_found"
    finally:
        db.close()


def test_order_lookup_respects_business_isolation(client):
    db = get_test_db(client)
    try:
        business = Business(
            name="Order Isolation Store",
            industry="Retail",
            description="Test business",
            currency="PKR",
            timezone="Asia/Karachi",
        )
        db.add(business)
        db.commit()
        db.refresh(business)

        order = Order(
            order_number="ORD-2001",
            customer_name="Another Customer",
            status="delivered",
            total_amount=3000,
            business_id=business.id,
        )
        db.add(order)
        db.commit()

        result = lookup_customer_order(
            db, 1, "Track my order ORD-2001"
        )

        assert result["status"] == "not_found"
    finally:
        db.close()
