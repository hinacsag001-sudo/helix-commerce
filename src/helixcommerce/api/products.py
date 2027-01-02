from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from helixcommerce.api.auth import require_business_member
from helixcommerce.api.schemas import ProductCreate
from helixcommerce.database.dependencies import get_db
from helixcommerce.database.models import Product, User


router = APIRouter(
    prefix="/products",
    tags=["Products"],
)


@router.post("/")
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    new_product = Product(
        name=product_data.name,
        description=product_data.description,
        price=product_data.price,
        stock_quantity=product_data.stock_quantity,
        category=product_data.category,
        business_id=current_user.business_id,
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return {
        "message": "Product created successfully!",
        "product": {
            "id": new_product.id,
            "name": new_product.name,
            "description": new_product.description,
            "price": new_product.price,
            "stock_quantity": new_product.stock_quantity,
            "category": new_product.category,
            "business_id": new_product.business_id,
        },
    }


@router.get("/")
def get_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    products = (
        db.query(Product)
        .filter(Product.business_id == current_user.business_id)
        .order_by(Product.id.desc())
        .all()
    )

    return {
        "total_products": len(products),
        "products": [
            {
                "id": product.id,
                "name": product.name,
                "description": product.description,
                "price": product.price,
                "stock_quantity": product.stock_quantity,
                "category": product.category,
                "business_id": product.business_id,
            }
            for product in products
        ],
    }


@router.get("/{product_id}")
def get_product_by_id(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    product = (
        db.query(Product)
        .filter(
            Product.id == product_id,
            Product.business_id == current_user.business_id,
        )
        .first()
    )

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found!")

    return {
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "price": product.price,
        "stock_quantity": product.stock_quantity,
        "category": product.category,
        "business_id": product.business_id,
    }


@router.put("/{product_id}")
def update_product(
    product_id: int,
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    product = (
        db.query(Product)
        .filter(
            Product.id == product_id,
            Product.business_id == current_user.business_id,
        )
        .first()
    )

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found!")

    product.name = product_data.name
    product.description = product_data.description
    product.price = product_data.price
    product.stock_quantity = product_data.stock_quantity
    product.category = product_data.category

    db.commit()
    db.refresh(product)

    return {
        "message": "Product updated successfully!",
        "product": {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "stock_quantity": product.stock_quantity,
            "category": product.category,
            "business_id": product.business_id,
        },
    }


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_business_member),
):
    product = (
        db.query(Product)
        .filter(
            Product.id == product_id,
            Product.business_id == current_user.business_id,
        )
        .first()
    )

    if product is None:
        raise HTTPException(status_code=404, detail="Product not found!")

    db.delete(product)
    db.commit()

    return {
        "message": "Product deleted successfully!",
        "deleted_product_id": product_id,
    }
