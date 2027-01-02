"""Idempotent demo seed script for HelixCommerce FYP-I."""
import os

from helixcommerce.core.security import hash_password
from helixcommerce.database.connection import SessionLocal
from helixcommerce.database.init_db import ensure_schema, generate_unique_slug
from helixcommerce.database.models import (
    AgentConfiguration,
    Business,
    KnowledgeBase,
    Order,
    Product,
    User,
)
from helixcommerce.services.embedding_storage import save_document_embedding


def seed_database() -> None:
    ensure_schema()
    db = SessionLocal()

    try:
        admin_email = os.getenv("ADMIN_EMAIL", "admin@helixcommerce.local")
        admin_password = os.getenv("ADMIN_PASSWORD", "Admin1234!")

        existing_admin = db.query(User).filter(User.email == admin_email).first()
        if existing_admin is None:
            admin = User(
                full_name="Platform Admin",
                email=admin_email,
                hashed_password=hash_password(admin_password),
                role="admin",
                is_active=True,
                business_id=None,
            )
            db.add(admin)
            db.commit()
            print(f"Created platform admin: {admin_email}")
        else:
            print(f"Platform admin already exists: {admin_email}")

        # Ensure existing demo business has a slug.
        demo_biz = db.query(Business).filter(Business.id == 1).first()
        if demo_biz is None:
            demo_biz = Business(
                name="Helix Demo Store",
                slug="helix-demo-store",
                industry="E-commerce",
                description="Modern everyday essentials with AI-powered shopping and instant support.",
                currency="PKR",
                timezone="Asia/Karachi",
                website="http://127.0.0.1:8000/shop/helix-demo-store",
                tone="warm, helpful, and concise",
                status="active",
            )
            db.add(demo_biz)
            db.flush()

            owner = User(
                full_name="Demo Owner",
                email="owner@helixcommerce.local",
                hashed_password=hash_password("Owner1234!"),
                role="owner",
                is_active=True,
                business_id=demo_biz.id,
            )
            db.add(owner)

            db.add_all(
                [
                    Product(
                        name="Minimalist Leather Tote",
                        description="Full-grain everyday tote bag with padded laptop sleeve.",
                        price=6500,
                        stock_quantity=14,
                        category="Bags",
                        business_id=demo_biz.id,
                    ),
                    Product(
                        name="Wireless Noise-Canceling Headphones",
                        description="Over-ear headphones with 30-hour battery and quick charge.",
                        price=14900,
                        stock_quantity=8,
                        category="Audio",
                        business_id=demo_biz.id,
                    ),
                    Product(
                        name="Ceramic Travel Mug",
                        description="Double-walled insulated ceramic mug for hot or cold drinks.",
                        price=2400,
                        stock_quantity=25,
                        category="Lifestyle",
                        business_id=demo_biz.id,
                    ),
                    Product(
                        name="Mechanical Desk Keyboard",
                        description="Compact 75% tactile wireless keyboard with aluminum frame.",
                        price=12500,
                        stock_quantity=0,
                        category="Tech",
                        business_id=demo_biz.id,
                    ),
                ]
            )

            kb_docs = [
                KnowledgeBase(
                    title="Shipping Policy",
                    category="shipping",
                    content="We ship nationwide within 2 to 5 business days. Standard shipping costs PKR 250 and orders above PKR 5,000 qualify for free delivery.",
                    business_id=demo_biz.id,
                ),
                KnowledgeBase(
                    title="Return Policy",
                    category="return",
                    content="You can return unused items in original packaging within 14 days of delivery for an exchange or full refund.",
                    business_id=demo_biz.id,
                ),
                KnowledgeBase(
                    title="Refund Policy",
                    category="refund",
                    content="Approved refunds are processed back to your original payment method within 5 to 7 business days after inspection.",
                    business_id=demo_biz.id,
                ),
                KnowledgeBase(
                    title="Payment Methods",
                    category="payment",
                    content="We accept Cash on Delivery (COD), debit/credit cards, and direct bank transfers.",
                    business_id=demo_biz.id,
                ),
            ]
            db.add_all(kb_docs)
            db.flush()

            for doc in kb_docs:
                save_document_embedding(db, doc)

            db.add_all(
                [
                    Order(
                        order_number="ORD-1001",
                        customer_name="Ayesha Khan",
                        status="shipped",
                        total_amount=6500,
                        business_id=demo_biz.id,
                    ),
                    Order(
                        order_number="ORD-1002",
                        customer_name="Bilal Ahmed",
                        status="processing",
                        total_amount=14900,
                        business_id=demo_biz.id,
                    ),
                    AgentConfiguration(business_id=demo_biz.id, agent_name="support", enabled=True),
                    AgentConfiguration(business_id=demo_biz.id, agent_name="sales", enabled=True),
                ]
            )

            db.commit()
            print("Seeded Helix Demo Store and owner@helixcommerce.local.")
        else:
            if not demo_biz.slug:
                demo_biz.slug = generate_unique_slug(db, demo_biz.name, exclude_id=demo_biz.id)
                db.commit()

        # Also seed a second distinct store to showcase strict tenant isolation & grounded agents.
        second_slug = "noor-beauty"
        second_biz = db.query(Business).filter(Business.slug == second_slug).first()
        if second_biz is None:
            second_biz = Business(
                name="Noor Beauty Studio",
                slug=second_slug,
                industry="Beauty & Skincare",
                description="Cruelty-free botanical skincare formulated for humid climates.",
                currency="PKR",
                timezone="Asia/Karachi",
                website="http://127.0.0.1:8000/shop/noor-beauty",
                tone="calm, consultative, and skincare-expert",
                status="active",
            )
            db.add(second_biz)
            db.flush()

            noor_owner = db.query(User).filter(User.email == "noor@helixcommerce.local").first()
            if noor_owner is None:
                db.add(
                    User(
                        full_name="Noor Fatima",
                        email="noor@helixcommerce.local",
                        hashed_password=hash_password("Noor1234!"),
                        role="owner",
                        is_active=True,
                        business_id=second_biz.id,
                    )
                )

            db.add_all(
                [
                    Product(
                        name="Vitamin C Glow Serum",
                        description="Brightening 15% Vitamin C serum with niacinamide.",
                        price=3200,
                        stock_quantity=30,
                        category="Skincare",
                        business_id=second_biz.id,
                    ),
                    Product(
                        name="Hydrating Rose Mist",
                        description="Alcohol-free soothing rose water facial mist.",
                        price=1850,
                        stock_quantity=18,
                        category="Skincare",
                        business_id=second_biz.id,
                    ),
                ]
            )

            noor_docs = [
                KnowledgeBase(
                    title="Noor Shipping Policy",
                    category="shipping",
                    content="Noor Beauty Studio ships nationwide in 1 to 3 business days. Free express shipping on orders above PKR 4,000; otherwise PKR 200.",
                    business_id=second_biz.id,
                ),
                KnowledgeBase(
                    title="Noor Return Policy",
                    category="return",
                    content="Unopened skincare products can be returned within 7 days of delivery. Opened products cannot be returned for hygiene reasons.",
                    business_id=second_biz.id,
                ),
            ]
            db.add_all(noor_docs)
            db.flush()
            for doc in noor_docs:
                save_document_embedding(db, doc)

            db.add_all(
                [
                    Order(
                        order_number="ORD-2001",
                        customer_name="Sana Tariq",
                        status="delivered",
                        total_amount=5050,
                        business_id=second_biz.id,
                    ),
                    AgentConfiguration(business_id=second_biz.id, agent_name="support", enabled=True),
                    AgentConfiguration(business_id=second_biz.id, agent_name="sales", enabled=True),
                ]
            )

            db.commit()
            print("Seeded Noor Beauty Studio and noor@helixcommerce.local.")
        else:
            print("Noor Beauty Studio already exists.")
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
