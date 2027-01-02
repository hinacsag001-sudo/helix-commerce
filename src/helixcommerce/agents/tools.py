"""
Controlled, Pydantic-validated, strictly business-scoped agent tools.
Matches FYP-I Week 9 & Section 4.4: DB queries are the single source of truth.
"""
import re
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from helixcommerce.database.models import Business, KnowledgeBase, Order, Product
from helixcommerce.services.hybrid_retrieval import retrieve_hybrid_knowledge_with_scores


class BusinessContext(BaseModel):
    business_id: int
    name: str
    slug: str | None = None
    industry: str | None = None
    description: str | None = None
    currency: str = "PKR"
    timezone: str = "Asia/Karachi"
    website: str | None = None
    tone: str = "friendly and professional"
    policy_titles: list[str] = Field(default_factory=list)


class ProductSearchInput(BaseModel):
    business_id: int
    query: str
    limit: int = Field(default=5, ge=1, le=20)


class ProductResult(BaseModel):
    id: int
    name: str
    description: str | None = None
    price: float
    category: str | None = None
    stock_quantity: int


class InventoryCheckInput(BaseModel):
    business_id: int
    product_id: int


class OrderLookupInput(BaseModel):
    business_id: int
    order_number: str
    customer_name: str


def get_business_profile(db: Session, business_id: int) -> BusinessContext | None:
    business = db.query(Business).filter(Business.id == business_id).first()
    if business is None:
        return None

    policy_titles = [
        row[0]
        for row in db.query(KnowledgeBase.title)
        .filter(KnowledgeBase.business_id == business_id)
        .all()
    ]

    return BusinessContext(
        business_id=business.id,
        name=business.name,
        slug=business.slug,
        industry=business.industry,
        description=business.description,
        currency=business.currency or "PKR",
        timezone=business.timezone or "Asia/Karachi",
        website=business.website,
        tone=business.tone or "friendly and professional",
        policy_titles=policy_titles,
    )


def search_products(db: Session, params: ProductSearchInput) -> list[ProductResult]:
    query = params.query.strip().lower()
    products = (
        db.query(Product)
        .filter(
            Product.business_id == params.business_id,
            Product.stock_quantity > 0,
        )
        .all()
    )
    if not products:
        return []

    stop_words = {
        "the", "and", "for", "with", "what", "this", "that", "show", "give",
        "price", "cost", "much", "how", "have", "any", "are", "you", "your",
        "from", "about", "buy", "want", "need", "looking", "please", "tell",
        "product", "products", "available", "stock", "details", "item", "items",
    }
    keywords = [
        word
        for word in re.findall(r"\b[a-z0-9]+\b", query)
        if len(word) > 2 and word not in stop_words
    ]

    scored: list[tuple[int, Product]] = []
    for product in products:
        searchable_text = " ".join(
            [product.name or "", product.description or "", product.category or ""]
        ).lower()
        searchable_words = set(re.findall(r"\b[a-z0-9]+\b", searchable_text))

        if keywords:
            overlap = sum(1 for kw in keywords if kw in searchable_words)
            if overlap > 0:
                scored.append((overlap, product))
        else:
            # Generic catalog question ("what products do you have?") -> show featured in-stock items.
            scored.append((1, product))

    scored.sort(key=lambda pair: (-pair[0], pair[1].id))
    return [
        ProductResult(
            id=p.id,
            name=p.name,
            description=p.description,
            price=p.price,
            category=p.category,
            stock_quantity=p.stock_quantity,
        )
        for _, p in scored[: params.limit]
    ]


def check_inventory(db: Session, params: InventoryCheckInput) -> ProductResult | None:
    product = (
        db.query(Product)
        .filter(
            Product.id == params.product_id,
            Product.business_id == params.business_id,
        )
        .first()
    )
    if product is None:
        return None
    return ProductResult(
        id=product.id,
        name=product.name,
        description=product.description,
        price=product.price,
        category=product.category,
        stock_quantity=product.stock_quantity,
    )


def search_knowledge_base(
    db: Session,
    business_id: int,
    query: str,
    limit: int = 5,
    category: str | None = None,
) -> list[dict]:
    return retrieve_hybrid_knowledge_with_scores(
        db=db,
        business_id=business_id,
        query=query,
        limit=limit,
        category=category,
    )


def get_order_status(db: Session, params: OrderLookupInput) -> Order | None:
    """Strictly requires BOTH order_number and customer_name (case-insensitive) within business_id."""
    order_number = params.order_number.strip()
    customer_name = " ".join(params.customer_name.strip().lower().split())

    order = (
        db.query(Order)
        .filter(
            Order.business_id == params.business_id,
            Order.order_number.ilike(order_number),
        )
        .first()
    )
    if order is None:
        return None

    stored_name = " ".join((order.customer_name or "").strip().lower().split())
    if stored_name != customer_name:
        return None

    return order
