from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    description: str | None = None
    price: float = Field(gt=0)
    stock_quantity: int = Field(ge=0)
    category: str | None = None


class BusinessCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    industry: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    currency: str = Field(default="PKR", max_length=10)
    timezone: str = Field(default="Asia/Karachi", max_length=50)
    website: str | None = Field(default=None, max_length=255)
    tone: str = Field(default="friendly and professional", max_length=120)
    status: str = Field(default="active", pattern="^(active|suspended)$")


class AdminBusinessCreate(BusinessCreate):
    owner_full_name: str | None = Field(default=None, min_length=2, max_length=150)
    owner_email: str | None = Field(default=None, min_length=5, max_length=150)
    owner_password: str | None = Field(default=None, min_length=8, max_length=128)


class BusinessUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    industry: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    currency: str = Field(default="PKR", max_length=10)
    timezone: str = Field(default="Asia/Karachi", max_length=50)
    website: str | None = Field(default=None, max_length=255)
    tone: str = Field(default="friendly and professional", max_length=120)


class AdminBusinessUpdate(BusinessUpdate):
    status: str | None = Field(default=None, pattern="^(active|suspended)$")


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=8, max_length=128)
    business_name: str = Field(min_length=2, max_length=150)
    industry: str = Field(min_length=2, max_length=100)


class AdminOwnerCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=8, max_length=128)
    role: str = Field(default="owner", pattern="^(owner|staff)$")


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    is_active: bool = True
    business_id: int | None = None
    business_name: str | None = None
    business_slug: str | None = None
    business_status: str | None = None

    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=8, max_length=128)


class KnowledgeBaseCreate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    content: str = Field(min_length=5, max_length=5000)
    category: str = Field(min_length=2, max_length=100)


class KnowledgeBaseUpdate(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    content: str = Field(min_length=5, max_length=5000)
    category: str = Field(min_length=2, max_length=100)


class KnowledgeSearchRequest(BaseModel):
    query: str
    limit: int = 5


class CustomerChatRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    customer_name: str | None = Field(default=None, max_length=150)


class AgentConfigurationUpdate(BaseModel):
    enabled: bool


class OrderCreate(BaseModel):
    order_number: str = Field(min_length=3, max_length=100)
    customer_name: str = Field(min_length=2, max_length=150)
    status: str = Field(default="pending", min_length=2, max_length=50)
    total_amount: float = Field(gt=0)


class OrderUpdate(BaseModel):
    customer_name: str | None = Field(default=None, min_length=2, max_length=150)
    status: str | None = Field(default=None, min_length=2, max_length=50)
    total_amount: float | None = Field(default=None, gt=0)
