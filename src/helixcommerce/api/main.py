from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from helixcommerce.api.admin import router as admin_router
from helixcommerce.api.agent_management import router as agent_management_router
from helixcommerce.api.auth import router as auth_router
from helixcommerce.api.businesses import router as businesses_router
from helixcommerce.api.knowledge_base import router as knowledge_base_router
from helixcommerce.api.orders import router as orders_router
from helixcommerce.api.products import router as products_router
from helixcommerce.api.sales import router as sales_router
from helixcommerce.api.service import router as service_router
from helixcommerce.api.storefront import router as storefront_router
from helixcommerce.database.init_db import ensure_schema


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_schema()
    yield


app = FastAPI(
    title="HelixCommerce",
    description="Configurable Multi-Agent AI Business Automation Platform for E-Commerce",
    version="0.4.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
        "http://127.0.0.1:8000",
        "http://localhost:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "project": "HelixCommerce",
        "message": "Welcome to HelixCommerce Backend!",
        "status": "running",
        "version": "0.4.0",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "HelixCommerce",
    }


# Register API routers
app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(businesses_router)
app.include_router(products_router)
app.include_router(knowledge_base_router)
app.include_router(orders_router)
app.include_router(agent_management_router)
app.include_router(sales_router)
app.include_router(service_router)
app.include_router(storefront_router)

# Serve unified React web app (storefront + login + admin + business dashboards) with SPA fallback
STATIC_DIR = Path(__file__).parent / "static"
ASSETS_DIR = STATIC_DIR / "assets"

if ASSETS_DIR.exists():
    app.mount("/shop/assets", StaticFiles(directory=ASSETS_DIR), name="shop_assets")


@app.get("/shop", include_in_schema=False)
def shop_root():
    index_file = STATIC_DIR / "index.html"
    if not index_file.exists():
        raise HTTPException(status_code=404, detail="Frontend build not found.")
    return FileResponse(index_file)


@app.get("/shop/", include_in_schema=False)
def shop_root_slash():
    return shop_root()


@app.get("/shop/{full_path:path}", include_in_schema=False)
def shop_spa_fallback(full_path: str):
    if not STATIC_DIR.exists():
        raise HTTPException(status_code=404, detail="Frontend build not found.")

    candidate = (STATIC_DIR / full_path).resolve()
    try:
        candidate.relative_to(STATIC_DIR.resolve())
    except ValueError:
        raise HTTPException(status_code=404, detail="Not found.")

    if candidate.is_file():
        return FileResponse(candidate)

    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    raise HTTPException(status_code=404, detail="Frontend build not found.")
