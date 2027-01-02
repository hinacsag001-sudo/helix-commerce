from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from helixcommerce.api.auth import require_business_member
from helixcommerce.api.schemas import OrderCreate, OrderUpdate
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import Order, User


router = APIRouter(
    prefix="/orders",
    tags=["Orders"],
)


@router.get("/")
def list_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    orders = (
        db.query(Order)
        .filter(Order.business_id == current_user.business_id)
        .order_by(Order.id.desc())
        .all()
    )
    return {
        "total_orders": len(orders),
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
        ],
    }


@router.post("/", status_code=201)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    order_number = order_data.order_number.strip()
    existing = (
        db.query(Order)
        .filter(
            Order.business_id == current_user.business_id,
            Order.order_number.ilike(order_number),
        )
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="Order number already exists.")

    order = Order(
        order_number=order_number,
        customer_name=order_data.customer_name.strip(),
        status=order_data.status.strip(),
        total_amount=order_data.total_amount,
        business_id=current_user.business_id,
    )
    db.add(order)
    db.commit()
    db.refresh(order)
    return {
        "message": "Order created successfully!",
        "order": {
            "id": order.id,
            "order_number": order.order_number,
            "customer_name": order.customer_name,
            "status": order.status,
            "total_amount": order.total_amount,
            "business_id": order.business_id,
        },
    }


@router.patch("/{order_id}")
def update_order(
    order_id: int,
    order_data: OrderUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    order = (
        db.query(Order)
        .filter(
            Order.id == order_id,
            Order.business_id == current_user.business_id,
        )
        .first()
    )
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found!")

    if order_data.customer_name is not None:
        order.customer_name = order_data.customer_name.strip()
    if order_data.status is not None:
        order.status = order_data.status.strip()
    if order_data.total_amount is not None:
        order.total_amount = order_data.total_amount

    db.commit()
    db.refresh(order)
    return {
        "message": "Order updated successfully!",
        "order": {
            "id": order.id,
            "order_number": order.order_number,
            "customer_name": order.customer_name,
            "status": order.status,
            "total_amount": order.total_amount,
            "business_id": order.business_id,
        },
    }


@router.delete("/{order_id}")
def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    order = (
        db.query(Order)
        .filter(
            Order.id == order_id,
            Order.business_id == current_user.business_id,
        )
        .first()
    )
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found!")

    db.delete(order)
    db.commit()
    return {"message": "Order deleted successfully!", "deleted_order_id": order_id}
