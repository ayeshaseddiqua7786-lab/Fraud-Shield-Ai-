"""FastAPI entry point for Fraud Shield AI."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.deps import get_database
from app.routes import analyze, auth, demo, history, reports

settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    """Initialize SQLite schema on startup."""
    get_database()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
    description=(
        "AI-Powered Scam Detection & Real-Time Protection Platform. "
        "Spot It. Stop It. Before It Costs Anything."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list or ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analyze.router)
app.include_router(history.router)
app.include_router(reports.router)
app.include_router(demo.router)
app.include_router(auth.router)


@app.get("/api/health", tags=["Health"])
def health_check() -> dict[str, object]:
    """Return honest service health and Gemini API configuration status."""
    current = get_settings()
    return {
        "status": "ok",
        "app": current.app_name,
        "version": current.app_version,
        "gemini_configured": current.gemini_configured,
        "gemini_model": current.gemini_model if current.gemini_configured else None,
        "analysis_mode": "gemini_ai" if current.gemini_configured else "heuristic_fallback",
        "message": (
            "Gemini AI active"
            if current.gemini_configured
            else "GEMINI_API_KEY not set — running honest heuristic_fallback for text/URL/email/phone; multimodal image/audio requires GEMINI_API_KEY."
        ),
    }
