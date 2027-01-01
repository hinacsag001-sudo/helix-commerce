from pydantic import BaseModel, Field
from pydantic import ConfigDict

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
class BusinessUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=150)
    industry: str = Field(min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=1000)
    currency: str = Field(default="PKR", max_length=10)
    timezone: str = Field(default="Asia/Karachi", max_length=50)
    website: str | None = Field(default=None, max_length=255)
class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=150)

    email: str = Field(min_length=5, max_length=150)

    password: str = Field(min_length=8, max_length=128)

    business_name: str = Field(min_length=2, max_length=150)

    industry: str = Field(min_length=2, max_length=100)
class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    business_id: int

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
class AgentConfigurationUpdate(BaseModel):
    enabled: bool