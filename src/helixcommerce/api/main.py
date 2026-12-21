
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from helixcommerce.api.products import router as products_router
from helixcommerce.api.businesses import router as businesses_router
from helixcommerce.api.auth import router as auth_router
from helixcommerce.api.knowledge_base import router as knowledge_base_router
from helixcommerce.api.storefront import router as storefront_router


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


# Register API routers
app.include_router(products_router)
app.include_router(businesses_router)
app.include_router(auth_router)
app.include_router(knowledge_base_router)
app.include_router(storefront_router)


# Serve Customer Storefront
STATIC_DIR = Path(__file__).parent / "static"

app.mount(
    "/shop",
    StaticFiles(directory=STATIC_DIR, html=True),
    name="customer_storefront"
)
