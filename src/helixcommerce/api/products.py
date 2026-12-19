
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from helixcommerce.database.connection import SessionLocal
from helixcommerce.database.models import Product
from helixcommerce.api.schemas import ProductCreate
from helixcommerce.database.models import Product, User
from helixcommerce.api.auth import get_current_user
from helixcommerce.database.dependencies import get_db
router = APIRouter(
    prefix="/products",
    tags=["Products"]
)

# Add new product
@router.post("/")
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_product = Product(
        name=product_data.name,
        description=product_data.description,
        price=product_data.price,
        stock_quantity=product_data.stock_quantity,
        category=product_data.category,
        business_id=current_user.business_id
    )

    db.add(new_product)
    db.commit()
    db.refresh(new_product)

    return {
        "message": "Product created successfully!",
        "product": {
            "id": new_product.id,
            "name": new_product.name,
            "price": new_product.price,
            "stock_quantity": new_product.stock_quantity,
            "business_id": new_product.business_id
        }
    }

# Get all products of current user's business
@router.get("/")
def get_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    products = db.query(Product).filter(
        Product.business_id == current_user.business_id
    ).all()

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
                "business_id": product.business_id
            }
            for product in products
        ]
    }

# Get product by ID
@router.get("/{product_id}")
def get_product_by_id(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.business_id == current_user.business_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found!"
        )

    return {
        "id": product.id,
        "name": product.name,
        "description": product.description,
        "price": product.price,
        "stock_quantity": product.stock_quantity,
        "category": product.category,
        "business_id": product.business_id
    }


# Update product
@router.put("/{product_id}")
def update_product(
    product_id: int,
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.business_id == current_user.business_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found!"
        )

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
            "business_id": product.business_id
        }
    }


# Delete product
@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    product = db.query(Product).filter(
        Product.id == product_id,
        Product.business_id == current_user.business_id
    ).first()

    if product is None:
        raise HTTPException(
            status_code=404,
            detail="Product not found!"
        )

    db.delete(product)
    db.commit()

    return {
        "message": "Product deleted successfully!",
        "deleted_product_id": product_id
    }
