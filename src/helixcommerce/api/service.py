from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from helixcommerce.api.auth import require_business_member
from helixcommerce.api.storefront import orchestrator
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import User


router = APIRouter(
    prefix="/service",
    tags=["Service Agent"],
)


class ServiceQuery(BaseModel):
    customer_query: str = Field(min_length=1, max_length=500)
    customer_name: str | None = Field(default=None, max_length=150)


@router.post("/chat")
def service_chat(
    query_data: ServiceQuery,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    result = orchestrator.handle_request(
        db=db,
        business_id=current_user.business_id,
        customer_query=query_data.customer_query,
        customer_name=query_data.customer_name,
    )

    if result.get("agent") not in (None, "support"):
        raise HTTPException(
            status_code=400,
            detail="This query belongs to another agent.",
        )

    return result
