from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from helixcommerce.api.auth import require_business_member, require_business_owner
from helixcommerce.api.schemas import BusinessUpdate
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.init_db import generate_unique_slug
from helixcommerce.database.models import Business, User


router = APIRouter(
    prefix="/businesses",
    tags=["Businesses"],
)


def _serialize_business(business: Business) -> dict:
    return {
        "id": business.id,
        "name": business.name,
        "slug": business.slug,
        "industry": business.industry,
        "description": business.description,
        "currency": business.currency,
        "timezone": business.timezone,
        "website": business.website,
        "tone": business.tone,
        "status": business.status,
    }


@router.get("/")
def get_my_business(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    business = (
        db.query(Business)
        .filter(Business.id == current_user.business_id)
        .first()
    )
    if business is None:
        raise HTTPException(status_code=404, detail="Business not found!")
    return _serialize_business(business)


@router.get("/{business_id}")
def get_business_by_id(
    business_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    business = (
        db.query(Business)
        .filter(
            Business.id == business_id,
            Business.id == current_user.business_id,
        )
        .first()
    )
    if business is None:
        raise HTTPException(status_code=404, detail="Business not found!")
    return _serialize_business(business)


@router.put("/{business_id}")
def update_business(
    business_id: int,
    business_data: BusinessUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_owner),
):
    business = (
        db.query(Business)
        .filter(
            Business.id == business_id,
            Business.id == current_user.business_id,
        )
        .first()
    )
    if business is None:
        raise HTTPException(status_code=404, detail="Business not found!")

    business.name = business_data.name.strip()
    business.slug = generate_unique_slug(db, business_data.name, exclude_id=business.id)
    business.industry = business_data.industry.strip()
    business.description = business_data.description
    business.currency = business_data.currency
    business.timezone = business_data.timezone
    business.website = business_data.website
    business.tone = business_data.tone

    db.commit()
    db.refresh(business)
    return {
        "message": "Business updated successfully!",
        "business": _serialize_business(business),
    }


@router.delete("/{business_id}")
def delete_business_forbidden(
    business_id: int,
    current_user: User = Depends(require_business_owner),
):
    raise HTTPException(
        status_code=403,
        detail="Only the platform administrator can delete businesses (use /admin/businesses/{id}).",
    )
