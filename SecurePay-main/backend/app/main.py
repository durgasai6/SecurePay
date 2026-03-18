from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.core.config import settings
from app.routers import alerts, analytics, transactions


# ─────────────────────────────────────
# FastAPI App
# ─────────────────────────────────────

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="AI-powered Financial Fraud Detection API",
)


# ─────────────────────────────────────
# CORS Configuration
# ─────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────
# Routers
# ─────────────────────────────────────

app.include_router(transactions.router)
app.include_router(alerts.router)
app.include_router(analytics.router)


# ─────────────────────────────────────
# Root Endpoint
# ─────────────────────────────────────

@app.get("/")
async def root():
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


# ─────────────────────────────────────
# Health Check Endpoint
# ─────────────────────────────────────

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "backend",
        "ai_engine": settings.AI_ENGINE_URL
    }


# ─────────────────────────────────────
# Startup Event
# ─────────────────────────────────────

@app.on_event("startup")
async def startup():

    logger.info("🚀 BlockSmiths Backend Starting...")
    logger.info(f"API Name: {settings.APP_NAME}")
    logger.info(f"Version: {settings.APP_VERSION}")
    logger.info(f"AI Engine URL: {settings.AI_ENGINE_URL}")
    logger.info("Backend ready.")


# ─────────────────────────────────────
# Shutdown Event
# ─────────────────────────────────────

@app.on_event("shutdown")
async def shutdown():

    logger.info("🛑 Backend shutting down...")
