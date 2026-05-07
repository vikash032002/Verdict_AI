from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import Base, engine
from . import models  # noqa: F401
from .routers.dashboard import router as dashboard_router
from .routers.judgments import router as judgments_router
from .routers.verification import router as verification_router

app = FastAPI(title="Verdict_AI Backend (Hackathon)", version="0.3.0")

origins = [o.strip() for o in settings.cors_origins.split(",") if o.strip()]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(judgments_router)
app.include_router(verification_router)
app.include_router(dashboard_router)


@app.on_event("startup")
def on_startup() -> None:
    if settings.auto_create_db:
        Base.metadata.create_all(bind=engine)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
