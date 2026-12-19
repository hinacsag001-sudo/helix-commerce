from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from helixcommerce.api.schemas import BusinessUpdate
from helixcommerce.api.auth import get_current_user
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import Business, User


router = APIRouter(
    prefix="/businesses",
    tags=["Businesses"]
)

# Get current user's business
@router.get("/")
def get_businesses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    business = db.query(Business).filter(
        Business.id == current_user.business_id
    ).first()

    if business is None:
        raise HTTPException(
            status_code=404,
            detail="Business not found!"
        )

    return {
        "id": business.id,
        "name": business.name,
        "industry": business.industry,
        "description": business.description,
        "currency": business.currency,
        "timezone": business.timezone,
        "website": business.website
    }
# Get business by ID
@router.get("/{business_id}")
def get_business_by_id(
    business_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    business = db.query(Business).filter(
        Business.id == business_id,
        Business.id == current_user.business_id
    ).first()

    if business is None:
        raise HTTPException(
            status_code=404,
            detail="Business not found!"
        )

    return {
        "id": business.id,
        "name": business.name,
        "industry": business.industry,
        "description": business.description,
        "currency": business.currency,
        "timezone": business.timezone,
        "website": business.website
    }
# Update business
@router.put("/{business_id}")
def update_business(
    business_id: int,
    business_data: BusinessUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    business = db.query(Business).filter(
        Business.id == business_id,
        Business.id == current_user.business_id
    ).first()

    if business is None:
        raise HTTPException(
            status_code=404,
            detail="Business not found!"
        )

    business.name = business_data.name
    business.industry = business_data.industry
    business.description = business_data.description
    business.currency = business_data.currency
    business.timezone = business_data.timezone
    business.website = business_data.website

    db.commit()
    db.refresh(business)

    return {
        "message": "Business updated successfully!",
        "business": {
            "id": business.id,
            "name": business.name,
            "industry": business.industry,
            "description": business.description,
            "currency": business.currency,
            "timezone": business.timezone,
            "website": business.website
        }
    }
# Delete business
@router.delete("/{business_id}")
def delete_business(
    business_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    business = db.query(Business).filter(
        Business.id == business_id,
        Business.id == current_user.business_id
    ).first()

    if business is None:
        raise HTTPException(
            status_code=404,
            detail="Business not found!"
        )

    db.delete(business)
    db.commit()

    return {
        "message": "Business deleted successfully!",
        "deleted_business_id": business_id
    }