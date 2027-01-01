
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from helixcommerce.api.auth import get_current_user
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import User
from helixcommerce.agents.sales import sales_agent


router = APIRouter(
    prefix="/sales",
    tags=["Sales Agent"]
)


class SalesQuery(BaseModel):
    customer_query: str = Field(
        min_length=1,
        max_length=500
    )


@router.post("/recommendations")
def get_product_recommendations(
    query_data: SalesQuery,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if current_user.role not in ["owner", "admin"]:
        from fastapi import HTTPException

        raise HTTPException(
            status_code=403,
            detail="Only owners and admins can access Sales Agent."
        )

    return sales_agent(
        db=db,
        business_id=current_user.business_id,
        customer_query=query_data.customer_query
    )
