
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from helixcommerce.api.auth import get_current_user
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import User
from helixcommerce.api.storefront import orchestrator


router = APIRouter(
    prefix="/service",
    tags=["Service Agent"]
)


class ServiceQuery(BaseModel):
    customer_query: str = Field(
        min_length=1,
        max_length=500
    )


@router.post("/chat")
def service_chat(
    query_data: ServiceQuery,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["owner", "admin"]:
        raise HTTPException(
            status_code=403,
            detail="Only owners and admins can access Service Agent."
        )

    result = orchestrator.handle_request(
        db=db,
        business_id=current_user.business_id,
        customer_query=query_data.customer_query
    )

    if result.get("agent") not in [None, "support"]:
        raise HTTPException(
            status_code=400,
            detail="This query belongs to another agent."
        )

    return result
