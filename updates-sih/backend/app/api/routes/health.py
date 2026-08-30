from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.database import get_db
from app.db.models import Post
from app.schemas.topic import DataSourceStatusOut

router = APIRouter(tags=["health"])


@router.get("/health")
async def health(db: AsyncSession = Depends(get_db)):
    try:
        post_count = (await db.execute(select(func.count()).select_from(Post))).scalar_one()
        db_ok = True
    except Exception:
        post_count = 0
        db_ok = False

    return {
        "status": "ok" if db_ok else "degraded",
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "data_mode": settings.DATA_MODE,
        "database": "connected" if db_ok else "unavailable",
        "total_posts": post_count,
    }


@router.get("/status/sources", response_model=list[DataSourceStatusOut])
async def source_status():
    """Static/best-effort connectivity status per platform (see config.platform_status)."""
    status_map = settings.platform_status
    return [
        DataSourceStatusOut(
            platform=platform,
            status=status,
            source_type=settings.DATA_MODE,
            records_collected=0,
        )
        for platform, status in status_map.items()
    ]
