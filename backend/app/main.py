from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import admin, ai, analytics, auth, comments, reports
from app.core.config import settings
from app.db.base import Base
from app.db.database import engine

app = FastAPI(
    title="AI Bug Report Generator",
    description="AI-powered bug report analysis, generation and tracking system.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(reports.router)
app.include_router(ai.router)
app.include_router(comments.router)
app.include_router(analytics.router)
app.include_router(admin.router)


@app.on_event("startup")
def on_startup():
    # For a quick start / demo, tables are created automatically.
    # In production, use Alembic migrations instead (see README).
    Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"status": "ok", "service": "AI Bug Report Generator API"}


@app.get("/health")
def health():
    return {"status": "healthy"}
