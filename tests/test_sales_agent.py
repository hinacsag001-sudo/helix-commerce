
from helixcommerce.agents.sales import sales_agent
from helixcommerce.database.models import Business, Product


def test_sales_agent_returns_matching_products(client):
    db = next(client.app.dependency_overrides[
        __import__(
            "helixcommerce.database.dependencies",
            fromlist=["get_db"]
        ).get_db
    ]())

    try:
        product = Product(
            name="Leather Wallet",
            description="Premium leather wallet",
            price=1500,
            stock_quantity=5,
            category="Accessories",
            business_id=1,
        )
        db.add(product)
        db.commit()

        result = sales_agent(
            db=db,
            business_id=1,
            customer_query="Show me leather wallet",
        )

        assert result["status"] == "success"
        assert any(
            item["name"] == "Leather Wallet"
            for item in result["products"]
        )
    finally:
        db.close()


def test_sales_agent_excludes_out_of_stock_products(client):
    db = next(client.app.dependency_overrides[
        __import__(
            "helixcommerce.database.dependencies",
            fromlist=["get_db"]
        ).get_db
    ]())

    try:
        product = Product(
            name="Leather Bag",
            description="Premium leather bag",
            price=3000,
            stock_quantity=0,
            category="Bags",
            business_id=1,
        )
        db.add(product)
        db.commit()

        result = sales_agent(
            db=db,
            business_id=1,
            customer_query="Show me leather bag",
        )

        assert result["status"] == "not_found"
        assert result["products"] == []
    finally:
        db.close()


def test_sales_agent_empty_query(client):
    db = next(client.app.dependency_overrides[
        __import__(
            "helixcommerce.database.dependencies",
            fromlist=["get_db"]
        ).get_db
    ]())

    try:
        result = sales_agent(
            db=db,
            business_id=1,
            customer_query="",
        )

        assert result["status"] == "error"
    finally:
        db.close()

def test_sales_agent_does_not_return_other_business_products(client):
    db = next(client.app.dependency_overrides[
        __import__(
            "helixcommerce.database.dependencies",
            fromlist=["get_db"]
        ).get_db
    ]())

    try:
        business = Business(
            name="Sales Isolation Store",
            industry="Home Decor",
            description="Isolation test business",
            currency="PKR",
            timezone="Asia/Karachi",
        )
        db.add(business)
        db.commit()
        db.refresh(business)

        product = Product(
            name="Copper Lantern",
            description="Handcrafted copper lantern",
            price=2500,
            stock_quantity=5,
            category="Home Decor",
            business_id=business.id,
        )
        db.add(product)
        db.commit()

        result = sales_agent(
            db=db,
            business_id=1,
            customer_query="Show me copper lantern",
        )

        assert result["status"] == "not_found"
        assert result["products"] == []

    finally:
        db.close()

