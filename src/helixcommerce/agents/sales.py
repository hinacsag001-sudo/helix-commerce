import re
from sqlalchemy.orm import Session

from helixcommerce.database.models import Product


def sales_agent(db: Session, business_id: int, customer_query: str):
    """
    Provides basic product recommendations using business-specific
    product data and deterministic keyword matching.
    """

    if not customer_query or not customer_query.strip():
        return {
            "status": "error",
            "message": "Customer query cannot be empty.",
            "products": [],
        }

    query = customer_query.strip().lower()

    products = (
        db.query(Product)
        .filter(
            Product.business_id == business_id,
            Product.stock_quantity > 0,
        )
        .all()
    )

    if not products:
        return {
            "status": "not_found",
            "message": "No in-stock products are currently available.",
            "products": [],
        }

    keywords = [
        word
        for word in re.findall(r"\b[a-z0-9]+\b", query)
        if len(word) > 2
    ]

    matches = []

    for product in products:
        searchable_text = " ".join([
            product.name or "",
            product.description or "",
            product.category or "",
        ]).lower()

        searchable_words = set(
            re.findall(r"\b[a-z0-9]+\b", searchable_text)
        )

        if any(keyword in searchable_words for keyword in keywords):
            matches.append(product)
    if not matches:
        return {
            "status": "not_found",
            "message": "No matching products were found.",
            "products": [],
        }

    return {
        "status": "success",
        "message": "Here are some products matching your query.",
        "products": [
            {
                "id": product.id,
                "name": product.name,
                "description": product.description,
                "price": product.price,
                "category": product.category,
                "stock_quantity": product.stock_quantity,
            }
            for product in matches[:5]
        ],
    }
