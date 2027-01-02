from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from helixcommerce.api.auth import require_business_member
from helixcommerce.api.storefront import orchestrator
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import AgentConfiguration, User


router = APIRouter(
    prefix="/sales",
    tags=["Sales Agent"],
)


class SalesQuery(BaseModel):
    customer_query: str = Field(min_length=1, max_length=500)


@router.post("/recommendations")
def get_product_recommendations(
    query_data: SalesQuery,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    # Check business-level sales agent configuration via the same rule used by the orchestrator.
    config = (
        db.query(AgentConfiguration)
        .filter(
            AgentConfiguration.business_id == current_user.business_id,
            AgentConfiguration.agent_name == "sales",
        )
        .first()
    )
    if config is not None and not config.enabled:
        return {
            "status": "unavailable",
            "agent": "sales",
            "message": "The sales agent is disabled for this store.",
            "answer": "The sales assistant is currently disabled for this store.",
            "products": [],
        }

    sales_fn = orchestrator.registry.get_agent("sales")
    if sales_fn is None:
        return {
            "status": "unavailable",
            "agent": "sales",
            "message": "The sales agent is currently unavailable.",
            "answer": "The sales assistant is currently unavailable.",
            "products": [],
        }

    return sales_fn(
        db=db,
        business_id=current_user.business_id,
        customer_query=query_data.customer_query,
    )
