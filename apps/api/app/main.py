"""FastAPI entry point for FixPilot AI control-plane backend."""
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Ensure monorepo root is importable when running uvicorn from apps/api
REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from app.api.v1.router import router as v1_router
from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.services.workflow_service import ensure_default_org_and_project


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        ensure_default_org_and_project(db)
    finally:
        db.close()
    yield


settings = get_settings()
app = FastAPI(
    title=f"{settings.app_name} API",
    description="AI-Powered Autonomous Bug Resolution & Deployment Platform (Free-First Control Plane)",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(v1_router)


@app.get("/")
def root():
    return {
        "service": settings.app_name,
        "docs": "/docs",
        "health": "/api/v1/health",
        "billing_mode": settings.billing_mode,
    }
