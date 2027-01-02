from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from helixcommerce.api.auth import require_admin
from helixcommerce.api.schemas import (
    AdminBusinessCreate,
    AdminBusinessUpdate,
    AdminOwnerCreate,
    AgentConfigurationUpdate,
    KnowledgeBaseCreate,
    KnowledgeBaseUpdate,
    OrderCreate,
    OrderUpdate,
    ProductCreate,
)
from helixcommerce.core.security import hash_password
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.init_db import generate_unique_slug
from helixcommerce.database.models import (
    AgentConfiguration,
    Business,
    KnowledgeBase,
    KnowledgeEmbedding,
    Order,
    Product,
    User,
)
from helixcommerce.services.embedding_storage import (
    delete_document_embedding,
    save_document_embedding,
)


router = APIRouter(
    prefix="/admin",
    tags=["Platform Admin"],
    dependencies=[Depends(require_admin)],
)

SUPPORTED_AGENTS = {
    "support": True,
    "sales": True,
}


def _get_business_or_404(db: Session, business_id: int) -> Business:
    business = db.query(Business).filter(Business.id == business_id).first()
    if business is None:
        raise HTTPException(status_code=404, detail="Business not found.")
    return business


def _serialize_business(db: Session, business: Business) -> dict:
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
        "counts": {
            "products": db.query(Product).filter(Product.business_id == business.id).count(),
            "knowledge_articles": db.query(KnowledgeBase).filter(KnowledgeBase.business_id == business.id).count(),
            "orders": db.query(Order).filter(Order.business_id == business.id).count(),
            "users": db.query(User).filter(User.business_id == business.id).count(),
        },
    }


@router.get("/overview")
def get_platform_overview(db: Session = Depends(get_db)):
    total_businesses = db.query(Business).count()
    active_businesses = db.query(Business).filter(Business.status == "active").count()
    suspended_businesses = db.query(Business).filter(Business.status == "suspended").count()

    return {
        "total_businesses": total_businesses,
        "active_businesses": active_businesses,
        "suspended_businesses": suspended_businesses,
        "total_users": db.query(User).count(),
        "total_products": db.query(Product).count(),
        "total_knowledge_articles": db.query(KnowledgeBase).count(),
        "total_orders": db.query(Order).count(),
    }


@router.get("/users")
def list_users(db: Session = Depends(get_db)):
    users = db.query(User).order_by(User.id).all()
    businesses = {b.id: b for b in db.query(Business).all()}
    return {
        "users": [
            {
                "id": u.id,
                "full_name": u.full_name,
                "email": u.email,
                "role": u.role,
                "is_active": getattr(u, "is_active", True),
                "business_id": u.business_id,
                "business_name": businesses[u.business_id].name if u.business_id in businesses else None,
            }
            for u in users
        ]
    }


@router.get("/businesses")
def list_all_businesses(db: Session = Depends(get_db)):
    businesses = db.query(Business).order_by(Business.id).all()
    return {"businesses": [_serialize_business(db, b) for b in businesses]}


@router.post("/businesses", status_code=201)
def create_business(data: AdminBusinessCreate, db: Session = Depends(get_db)):
    slug = generate_unique_slug(db, data.name)
    business = Business(
        name=data.name.strip(),
        slug=slug,
        industry=data.industry.strip(),
        description=data.description,
        currency=data.currency,
        timezone=data.timezone,
        website=data.website,
        tone=data.tone,
        status=data.status,
    )

    if data.owner_email:
        if not data.owner_full_name or not data.owner_password:
            raise HTTPException(
                status_code=400,
                detail="owner_full_name and owner_password are required when owner_email is provided.",
            )
        existing_user = (
            db.query(User).filter(User.email == data.owner_email.strip().lower()).first()
        )
        if existing_user:
            raise HTTPException(status_code=400, detail="Owner email is already registered.")

    try:
        db.add(business)
        db.flush()

        db.add_all(
            [
                AgentConfiguration(business_id=business.id, agent_name="support", enabled=True),
                AgentConfiguration(business_id=business.id, agent_name="sales", enabled=True),
            ]
        )

        created_owner = None
        if data.owner_email:
            created_owner = User(
                full_name=data.owner_full_name.strip(),
                email=data.owner_email.strip().lower(),
                hashed_password=hash_password(data.owner_password),
                role="owner",
                is_active=True,
                business_id=business.id,
            )
            db.add(created_owner)

        db.commit()
        db.refresh(business)
    except Exception:
        db.rollback()
        raise

    return {
        "message": "Business created successfully.",
        "business": _serialize_business(db, business),
        "owner_email": created_owner.email if created_owner else None,
    }


@router.get("/businesses/{business_id}")
def get_business_detail(business_id: int, db: Session = Depends(get_db)):
    business = _get_business_or_404(db, business_id)
    return _serialize_business(db, business)


@router.put("/businesses/{business_id}")
def update_business(
    business_id: int,
    data: AdminBusinessUpdate,
    db: Session = Depends(get_db),
):
    business = _get_business_or_404(db, business_id)
    business.name = data.name.strip()
    business.slug = generate_unique_slug(db, data.name, exclude_id=business.id)
    business.industry = data.industry.strip()
    business.description = data.description
    business.currency = data.currency
    business.timezone = data.timezone
    business.website = data.website
    business.tone = data.tone
    if data.status is not None:
        business.status = data.status

    db.commit()
    db.refresh(business)
    return {
        "message": "Business updated successfully.",
        "business": _serialize_business(db, business),
    }


@router.delete("/businesses/{business_id}")
def delete_business(business_id: int, db: Session = Depends(get_db)):
    business = _get_business_or_404(db, business_id)

    try:
        doc_ids = [
            row[0]
            for row in db.query(KnowledgeBase.id)
            .filter(KnowledgeBase.business_id == business_id)
            .all()
        ]
        if doc_ids:
            db.query(KnowledgeEmbedding).filter(
                KnowledgeEmbedding.document_id.in_(doc_ids)
            ).delete(synchronize_session=False)

        db.query(KnowledgeBase).filter(KnowledgeBase.business_id == business_id).delete(
            synchronize_session=False
        )
        db.query(Product).filter(Product.business_id == business_id).delete(
            synchronize_session=False
        )
        db.query(Order).filter(Order.business_id == business_id).delete(
            synchronize_session=False
        )
        db.query(AgentConfiguration).filter(
            AgentConfiguration.business_id == business_id
        ).delete(synchronize_session=False)
        db.query(User).filter(User.business_id == business_id).delete(
            synchronize_session=False
        )
        db.delete(business)
        db.commit()
    except Exception:
        db.rollback()
        raise

    return {
        "message": "Business and associated records deleted successfully.",
        "deleted_business_id": business_id,
    }


@router.post("/businesses/{business_id}/users", status_code=201)
def add_business_user(
    business_id: int,
    data: AdminOwnerCreate,
    db: Session = Depends(get_db),
):
    _get_business_or_404(db, business_id)
    email = data.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=400, detail="Email already registered.")

    user = User(
        full_name=data.full_name.strip(),
        email=email,
        hashed_password=hash_password(data.password),
        role=data.role,
        is_active=True,
        business_id=business_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role,
        "business_id": user.business_id,
    }


# ---------- Admin management of a specific business's resources ----------

@router.get("/businesses/{business_id}/products")
def admin_list_products(business_id: int, db: Session = Depends(get_db)):
    _get_business_or_404(db, business_id)
    products = (
        db.query(Product)
        .filter(Product.business_id == business_id)
        .order_by(Product.id.desc())
        .all()
    )
    return {
        "products": [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "price": p.price,
                "stock_quantity": p.stock_quantity,
                "category": p.category,
                "business_id": p.business_id,
            }
            for p in products
        ]
    }


@router.post("/businesses/{business_id}/products", status_code=201)
def admin_create_product(
    business_id: int,
    data: ProductCreate,
    db: Session = Depends(get_db),
):
    _get_business_or_404(db, business_id)
    product = Product(
        name=data.name,
        description=data.description,
        price=data.price,
        stock_quantity=data.stock_quantity,
        category=data.category,
        business_id=business_id,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return {
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "price": product.price,
        "stock_quantity": product.stock_quantity,
        "category": product.category,
        "business_id": product.business_id,
    }


@router.put("/businesses/{business_id}/products/{product_id}")
def admin_update_product(
    business_id: int,
    product_id: int,
    data: ProductCreate,
    db: Session = Depends(get_db),
):
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.business_id == business_id)
        .first()
    )
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found.")
    product.name = data.name
    product.description = data.description
    product.price = data.price
    product.stock_quantity = data.stock_quantity
    product.category = data.category
    db.commit()
    db.refresh(product)
    return {"message": "Product updated successfully.", "id": product.id}


@router.delete("/businesses/{business_id}/products/{product_id}")
def admin_delete_product(business_id: int, product_id: int, db: Session = Depends(get_db)):
    product = (
        db.query(Product)
        .filter(Product.id == product_id, Product.business_id == business_id)
        .first()
    )
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found.")
    db.delete(product)
    db.commit()
    return {"message": "Product deleted successfully.", "deleted_product_id": product_id}


@router.get("/businesses/{business_id}/knowledge-base")
def admin_list_kb(business_id: int, db: Session = Depends(get_db)):
    _get_business_or_404(db, business_id)
    docs = (
        db.query(KnowledgeBase)
        .filter(KnowledgeBase.business_id == business_id)
        .order_by(KnowledgeBase.id.desc())
        .all()
    )
    return {
        "articles": [
            {
                "id": d.id,
                "title": d.title,
                "content": d.content,
                "category": d.category,
                "business_id": d.business_id,
            }
            for d in docs
        ]
    }


@router.post("/businesses/{business_id}/knowledge-base", status_code=201)
def admin_create_kb(
    business_id: int,
    data: KnowledgeBaseCreate,
    db: Session = Depends(get_db),
):
    _get_business_or_404(db, business_id)
    doc = KnowledgeBase(
        title=data.title,
        content=data.content,
        category=data.category,
        business_id=business_id,
    )
    try:
        db.add(doc)
        db.flush()
        save_document_embedding(db, doc)
        db.commit()
        db.refresh(doc)
        return {
            "id": doc.id,
            "title": doc.title,
            "content": doc.content,
            "category": doc.category,
            "business_id": doc.business_id,
        }
    except Exception:
        db.rollback()
        raise


@router.put("/businesses/{business_id}/knowledge-base/{document_id}")
def admin_update_kb(
    business_id: int,
    document_id: int,
    data: KnowledgeBaseUpdate,
    db: Session = Depends(get_db),
):
    doc = (
        db.query(KnowledgeBase)
        .filter(KnowledgeBase.id == document_id, KnowledgeBase.business_id == business_id)
        .first()
    )
    if doc is None:
        raise HTTPException(status_code=404, detail="Knowledge document not found.")
    try:
        doc.title = data.title
        doc.content = data.content
        doc.category = data.category
        save_document_embedding(db, doc)
        db.commit()
        db.refresh(doc)
        return {"message": "Knowledge document updated successfully.", "id": doc.id}
    except Exception:
        db.rollback()
        raise


@router.delete("/businesses/{business_id}/knowledge-base/{document_id}")
def admin_delete_kb(business_id: int, document_id: int, db: Session = Depends(get_db)):
    doc = (
        db.query(KnowledgeBase)
        .filter(KnowledgeBase.id == document_id, KnowledgeBase.business_id == business_id)
        .first()
    )
    if doc is None:
        raise HTTPException(status_code=404, detail="Knowledge document not found.")
    try:
        delete_document_embedding(db, document_id)
        db.delete(doc)
        db.commit()
        return {"message": "Knowledge document deleted successfully.", "deleted_document_id": document_id}
    except Exception:
        db.rollback()
        raise


@router.get("/businesses/{business_id}/orders")
def admin_list_orders(business_id: int, db: Session = Depends(get_db)):
    _get_business_or_404(db, business_id)
    orders = (
        db.query(Order)
        .filter(Order.business_id == business_id)
        .order_by(Order.id.desc())
        .all()
    )
    return {
        "orders": [
            {
                "id": o.id,
                "order_number": o.order_number,
                "customer_name": o.customer_name,
                "status": o.status,
                "total_amount": o.total_amount,
                "business_id": o.business_id,
            }
            for o in orders
        ]
    }


@router.post("/businesses/{business_id}/orders", status_code=201)
def admin_create_order(business_id: int, data: OrderCreate, db: Session = Depends(get_db)):
    _get_business_or_404(db, business_id)
    existing = (
        db.query(Order)
        .filter(Order.business_id == business_id, Order.order_number == data.order_number.strip())
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Order number already exists for this business.")
    order = Order(
        order_number=data.order_number.strip(),
        customer_name=data.customer_name.strip(),
        status=data.status.strip(),
        total_amount=data.total_amount,
        business_id=business_id,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return {
        "id": order.id,
        "order_number": order.order_number,
        "customer_name": order.customer_name,
        "status": order.status,
        "total_amount": order.total_amount,
        "business_id": order.business_id,
    }


@router.patch("/businesses/{business_id}/orders/{order_id}")
def admin_update_order(
    business_id: int,
    order_id: int,
    data: OrderUpdate,
    db: Session = Depends(get_db),
):
    order = (
        db.query(Order)
        .filter(Order.id == order_id, Order.business_id == business_id)
        .first()
    )
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found.")
    if data.customer_name is not None:
        order.customer_name = data.customer_name.strip()
    if data.status is not None:
        order.status = data.status.strip()
    if data.total_amount is not None:
        order.total_amount = data.total_amount
    db.commit()
    db.refresh(order)
    return {"message": "Order updated successfully.", "id": order.id}


@router.get("/businesses/{business_id}/agents")
def admin_list_agents(business_id: int, db: Session = Depends(get_db)):
    _get_business_or_404(db, business_id)
    configs = {}
    for agent_name, default_enabled in SUPPORTED_AGENTS.items():
        cfg = (
            db.query(AgentConfiguration)
            .filter(
                AgentConfiguration.business_id == business_id,
                AgentConfiguration.agent_name == agent_name,
            )
            .first()
        )
        if cfg is None:
            cfg = AgentConfiguration(
                business_id=business_id,
                agent_name=agent_name,
                enabled=default_enabled,
            )
            db.add(cfg)
            db.flush()
        configs[agent_name] = {"enabled": cfg.enabled}
    db.commit()
    return {"business_id": business_id, "agents": configs}


@router.patch("/businesses/{business_id}/agents/{agent_name}")
def admin_update_agent(
    business_id: int,
    agent_name: str,
    data: AgentConfigurationUpdate,
    db: Session = Depends(get_db),
):
    _get_business_or_404(db, business_id)
    normalized = agent_name.strip().lower()
    if normalized not in SUPPORTED_AGENTS:
        raise HTTPException(status_code=404, detail="Agent is not currently available.")

    cfg = (
        db.query(AgentConfiguration)
        .filter(
            AgentConfiguration.business_id == business_id,
            AgentConfiguration.agent_name == normalized,
        )
        .first()
    )
    if cfg is None:
        cfg = AgentConfiguration(
            business_id=business_id,
            agent_name=normalized,
            enabled=data.enabled,
        )
        db.add(cfg)
    else:
        cfg.enabled = data.enabled
    db.commit()
    db.refresh(cfg)
    return {
        "message": "Agent configuration updated successfully.",
        "business_id": business_id,
        "agent_name": cfg.agent_name,
        "enabled": cfg.enabled,
    }
