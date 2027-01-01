
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import Business, Product
from helixcommerce.api.schemas import CustomerChatRequest
from helixcommerce.agents.customer_support import customer_support_agent
from helixcommerce.agents.registry import AgentRegistry
from helixcommerce.agents.orchestrator import AgentOrchestrator
from helixcommerce.agents.sales import sales_agent


router = APIRouter(
    prefix="/store",
    tags=["Customer Storefront"]
)
agent_registry = AgentRegistry()

agent_registry.register_agent(
    name="support",
    agent=customer_support_agent
)
agent_registry.register_agent(name="sales", agent=sales_agent)

orchestrator = AgentOrchestrator(agent_registry)


@router.get("/{business_id}")
def get_storefront(
    business_id: int,
    db: Session = Depends(get_db)
):
    business = db.query(Business).filter(
        Business.id == business_id
    ).first()

    if business is None:
        raise HTTPException(
            status_code=404,
            detail="Store not found."
        )

    products = db.query(Product).filter(
        Product.business_id == business_id
    ).all()

    return {
        "business": {
            "id": business.id,
            "name": business.name,
            "industry": business.industry,
            "description": business.description,
            "currency": business.currency,
            "website": business.website
        },
        "total_products": len(products),
        "products": [
            {
                "id": product.id,
                "name": product.name,
                "description": product.description,
                "price": product.price,
                "category": product.category,
                "in_stock": product.stock_quantity > 0
            }
            for product in products
        ]
    }
@router.post("/{business_id}/chat")
def customer_chat(
    business_id: int,
    request: CustomerChatRequest,
    db: Session = Depends(get_db)
):
    business = db.query(Business).filter(
        Business.id == business_id
    ).first()

    if business is None:
        raise HTTPException(
            status_code=404,
            detail="Store not found."
        )

    orchestration_result = orchestrator.handle_request(
        db=db,
        business_id=business_id,
        customer_query=request.query
    )

    if orchestration_result["status"] == "success":
        result = orchestration_result["result"].copy()
        result["agent"] = orchestration_result["agent"]
    else:
        result = orchestration_result

    return {
        "store_name": business.name,
        "query": request.query,
        "response": result
    }