from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.core.config import settings
from app.api import auth, market, news, ai_routes, realtime
from app.websockets.handler import websocket_endpoint
from app.core.cache import cache_get
import logging

logging.basicConfig(level=getattr(logging, settings.LOG_LEVEL))
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting FUNDA API...")

    try:
        from app.core.database import AsyncSessionLocal
        async with AsyncSessionLocal() as session:
            await session.execute(__import__('sqlalchemy').text("SELECT 1"))
        logger.info("Database connection: OK")
    except Exception as e:
        logger.error(f"Database connection FAILED: {e}")

    try:
        redis_ok = await cache_get("__health_check__")
        logger.info("Redis connection: OK" if redis_ok is not None else "Redis: unavailable (running without cache)")
    except Exception as e:
        logger.warning(f"Redis connection check failed: {e} (running without cache)")

    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="FUNDA - Fundamental Analysis API",
    description="AI-Powered Fundamental Analysis for Gold and US100",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(market.router, prefix="/api/v1")
app.include_router(news.router, prefix="/api/v1")
app.include_router(ai_routes.router, prefix="/api/v1")
app.include_router(realtime.router, prefix="/api/v1")

app.websocket("/ws")(websocket_endpoint)


@app.get("/")
async def root():
    return {"message": "FUNDA - Fundamental Analysis API", "version": "2.0.0", "status": "running"}


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "2.0.0"}
