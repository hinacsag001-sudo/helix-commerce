import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from helixcommerce.api.schemas import UserCreate, UserLogin, UserResponse
from helixcommerce.core.security import (
    ALGORITHM,
    SECRET_KEY,
    create_access_token,
    hash_password,
    verify_password,
)
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.init_db import generate_unique_slug
from helixcommerce.database.models import AgentConfiguration, Business, User


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)

bearer_scheme = HTTPBearer()


def serialize_user_with_business(db: Session, user: User) -> dict:
    business = None
    if user.business_id is not None:
        business = db.query(Business).filter(Business.id == user.business_id).first()

    return {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role,
        "is_active": getattr(user, "is_active", True),
        "business_id": user.business_id,
        "business_name": business.name if business else None,
        "business_slug": business.slug if business else None,
        "business_status": business.status if business else None,
    }


def _redirect_for_role(role: str) -> str:
    if role == "admin":
        return "/admin"
    if role in ("owner", "staff"):
        return "/dashboard"
    return "/"


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    token = credentials.credentials

    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid authentication token")
        user_id = int(user_id)
    except (jwt.InvalidTokenError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    if not getattr(user, "is_active", True):
        raise HTTPException(status_code=403, detail="Account is disabled")

    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Platform administrator access is required.",
        )
    return current_user


def require_business_member(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    if current_user.role not in ("owner", "staff") or current_user.business_id is None:
        raise HTTPException(
            status_code=403,
            detail="Business account access is required.",
        )
    business = db.query(Business).filter(Business.id == current_user.business_id).first()
    if business is None:
        raise HTTPException(status_code=404, detail="Business not found.")
    if business.status == "suspended":
        raise HTTPException(
            status_code=403,
            detail="This business has been suspended by the platform administrator.",
        )
    return current_user


def require_business_owner(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    if current_user.role != "owner" or current_user.business_id is None:
        raise HTTPException(
            status_code=403,
            detail="Only the business owner can perform this action.",
        )
    business = db.query(Business).filter(Business.id == current_user.business_id).first()
    if business is None:
        raise HTTPException(status_code=404, detail="Business not found.")
    if business.status == "suspended":
        raise HTTPException(
            status_code=403,
            detail="This business has been suspended by the platform administrator.",
        )
    return current_user


@router.post("/register", response_model=UserResponse, status_code=201)
def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    normalized_email = user_data.email.strip().lower()
    existing_user = db.query(User).filter(User.email == normalized_email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    slug = generate_unique_slug(db, user_data.business_name)
    new_business = Business(
        name=user_data.business_name.strip(),
        slug=slug,
        industry=user_data.industry.strip(),
        status="active",
    )
    db.add(new_business)
    db.flush()

    new_user = User(
        full_name=user_data.full_name.strip(),
        email=normalized_email,
        hashed_password=hash_password(user_data.password),
        role="owner",  # Public registration can never create a platform admin.
        is_active=True,
        business_id=new_business.id,
    )
    db.add(new_user)
    db.add_all(
        [
            AgentConfiguration(business_id=new_business.id, agent_name="support", enabled=True),
            AgentConfiguration(business_id=new_business.id, agent_name="sales", enabled=True),
        ]
    )

    try:
        db.commit()
        db.refresh(new_user)
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Registration failed")

    return serialize_user_with_business(db, new_user)


@router.post("/login")
def login_user(user_data: UserLogin, db: Session = Depends(get_db)):
    normalized_email = user_data.email.strip().lower()
    user = db.query(User).filter(User.email == normalized_email).first()

    if not user or not verify_password(user_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not getattr(user, "is_active", True):
        raise HTTPException(status_code=403, detail="Account is disabled")

    if user.role in ("owner", "staff") and user.business_id is not None:
        business = db.query(Business).filter(Business.id == user.business_id).first()
        if business is not None and business.status == "suspended":
            raise HTTPException(
                status_code=403,
                detail="This business is currently suspended. Please contact the administrator.",
            )

    access_token = create_access_token(
        data={
            "sub": str(user.id),
            "role": user.role,
            "business_id": user.business_id,
        }
    )

    serialized_user = serialize_user_with_business(db, user)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "role": user.role,
        "redirect_to": _redirect_for_role(user.role),
        "user": serialized_user,
    }


@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return serialize_user_with_business(db, current_user)
