
from fastapi import FastAPI
from helixcommerce.api.products import router as products_router
from helixcommerce.api.businesses import router as businesses_router
from helixcommerce.api.auth import router as auth_router
from helixcommerce.api.knowledge_base import router as knowledge_base_router

app = FastAPI(
    title="HelixCommerce",
    description="AI-Powered Sales, Service & Growth Platform",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "project": "HelixCommerce",
        "message": "Welcome to HelixCommerce Backend!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "HelixCommerce"
    }


# Register Products API
app.include_router(products_router)
app.include_router(businesses_router)
# Register Authentication API
app.include_router(auth_router)
app.include_router(knowledge_base_router)