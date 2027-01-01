
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    Text,
    Boolean,
    UniqueConstraint,
)
from .connection import Base
from .connection import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    description = Column(String(500), nullable=True)
    price = Column(Float, nullable=False)
    stock_quantity = Column(Integer, default=0)
    category = Column(String(100), nullable=True)

    business_id = Column(
        Integer,
        ForeignKey("businesses.id"),
        nullable=False
    )

class Business(Base):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    industry = Column(String(100), nullable=False)
    description = Column(String(1000), nullable=True)
    currency = Column(String(10), default="PKR")
    timezone = Column(String(50), default="Asia/Karachi")
    website = Column(String(255), nullable=True)
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(150), nullable=False)

    email = Column(
        String(150),
        unique=True,
        nullable=False,
        index=True
    )

    hashed_password = Column(String(255), nullable=False)

    role = Column(String(50), default="owner")

    business_id = Column(
        Integer,
        ForeignKey("businesses.id"),
        nullable=False
    )
class KnowledgeBase(Base):
    __tablename__ = "knowledge_base"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    content = Column(String(5000), nullable=False)
    category = Column(String(100), nullable=False)

    business_id = Column(
        Integer,
        ForeignKey("businesses.id"),
        nullable=False
    )

class KnowledgeEmbedding(Base):
    __tablename__ = "knowledge_embeddings"

    id = Column(Integer, primary_key=True, index=True)

    document_id = Column(
        Integer,
        ForeignKey("knowledge_base.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    embedding = Column(Text, nullable=False)
class AgentConfiguration(Base):
    __tablename__ = "agent_configurations"

    __table_args__ = (
        UniqueConstraint(
            "business_id",
            "agent_name",
            name="uq_business_agent"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    business_id = Column(
        Integer,
        ForeignKey("businesses.id"),
        nullable=False,
        index=True
    )

    agent_name = Column(String(100), nullable=False)

    enabled = Column(Boolean, default=True, nullable=False)

class Order(Base):
    __tablename__ = "orders"

    __table_args__ = (
        UniqueConstraint(
            "business_id",
            "order_number",
            name="uq_business_order_number"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    order_number = Column(String(100), nullable=False, index=True)

    customer_name = Column(String(150), nullable=False)

    status = Column(
        String(50),
        default="pending",
        nullable=False
    )

    total_amount = Column(Float, nullable=False)

    business_id = Column(
        Integer,
        ForeignKey("businesses.id"),
        nullable=False,
        index=True
    )
