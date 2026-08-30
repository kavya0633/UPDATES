from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import health, live, topics, trends
from app.core.config import settings
from app.core.logging import configure_logging, get_logger
from app.db.database import init_models

configure_logging()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.APP_NAME} in {settings.ENVIRONMENT} mode (DATA_MODE={settings.DATA_MODE})")
    await init_models()
    yield
    logger.info("Shutting down")


app = FastAPI(
    title=settings.APP_NAME,
    description=f"{settings.APP_TAGLINE} — Multi-platform social intelligence & public-conversation analytics.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(trends.router, prefix=settings.API_V1_PREFIX)
app.include_router(topics.router, prefix=settings.API_V1_PREFIX)
app.include_router(live.router, prefix=settings.API_V1_PREFIX)


@app.get("/")
async def root():
    return {
        "app": settings.APP_NAME,
        "tagline": settings.APP_TAGLINE,
        "docs": "/docs",
        "health": "/health",
        "data_mode": settings.DATA_MODE,
    }
