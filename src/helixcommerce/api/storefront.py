from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from helixcommerce.agents.customer_support import customer_support_agent
from helixcommerce.agents.orchestrator import AgentOrchestrator
from helixcommerce.agents.registry import AgentRegistry
from helixcommerce.agents.sales import sales_agent
from helixcommerce.api.schemas import CustomerChatRequest
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import Business, Product


router = APIRouter(
    prefix="/store",
    tags=["Customer Storefront"],
)

agent_registry = AgentRegistry()
agent_registry.register_agent(name="support", agent=customer_support_agent)
agent_registry.register_agent(name="sales", agent=sales_agent)

orchestrator = AgentOrchestrator(agent_registry)


def _resolve_business(db: Session, identifier: str) -> Business:
    cleaned = identifier.strip()
    business = None
    if cleaned.isdigit():
        business = db.query(Business).filter(Business.id == int(cleaned)).first()
    if business is None:
        business = db.query(Business).filter(Business.slug == cleaned.lower()).first()

    if business is None:
        raise HTTPException(status_code=404, detail="Store not found.")
    if business.status == "suspended":
        raise HTTPException(status_code=403, detail="This store is currently unavailable.")
    return business


@router.get("/")
def list_public_stores(db: Session = Depends(get_db)):
    businesses = (
        db.query(Business)
        .filter(Business.status == "active")
        .order_by(Business.id)
        .all()
    )
    return {
        "stores": [
            {
                "id": b.id,
                "name": b.name,
                "slug": b.slug,
                "industry": b.industry,
                "description": b.description,
                "currency": b.currency,
            }
            for b in businesses
        ]
    }


@router.get("/{business_identifier}")
def get_storefront(
    business_identifier: str,
    db: Session = Depends(get_db),
):
    business = _resolve_business(db, business_identifier)
    products = (
        db.query(Product)
        .filter(Product.business_id == business.id)
        .all()
    )

    return {
        "business": {
            "id": business.id,
            "name": business.name,
            "slug": business.slug,
            "industry": business.industry,
            "description": business.description,
            "currency": business.currency,
            "website": business.website,
            "tone": business.tone,
        },
        "total_products": len(products),
        "products": [
            {
                "id": product.id,
                "name": product.name,
                "description": product.description,
                "price": product.price,
                "category": product.category,
                "in_stock": product.stock_quantity > 0,
                "stock_quantity": product.stock_quantity,
            }
            for product in products
        ],
    }


@router.post("/{business_identifier}/chat")
def customer_chat(
    business_identifier: str,
    request: CustomerChatRequest,
    db: Session = Depends(get_db),
):
    business = _resolve_business(db, business_identifier)

    kwargs = {
        "db": db,
        "business_id": business.id,
        "customer_query": request.query,
    }
    if request.customer_name:
        kwargs["customer_name"] = request.customer_name

    orchestration_result = orchestrator.handle_request(**kwargs)

    if orchestration_result["status"] == "success":
        result = orchestration_result["result"].copy()
        result["agent"] = orchestration_result["agent"]
    else:
        result = orchestration_result

    return {
        "store_name": business.name,
        "store_slug": business.slug,
        "query": request.query,
        "response": result,
    }
