from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.database import get_db
from app.db.models import Post, Topic
from app.schemas.topic import CategoryOut, StoryOut, TrendingTopicOut
from app.services import analytics

router = APIRouter(tags=["home"])


async def _topic_summary(db: AsyncSession, topic: Topic) -> dict:
    total = (
        await db.execute(select(func.count()).select_from(Post).where(Post.topic_id == topic.id))
    ).scalar_one()
    last_post = (
        await db.execute(select(func.max(Post.created_at)).where(Post.topic_id == topic.id))
    ).scalar_one()
    updated_minutes_ago = 0
    if last_post:
        updated_minutes_ago = max(0, int((datetime.now(timezone.utc) - last_post).total_seconds() / 60))
    return {"total": total, "updated_minutes_ago": updated_minutes_ago}


@router.get("/trends", response_model=list[TrendingTopicOut])
async def get_trending_topics(db: AsyncSession = Depends(get_db)):
    topics = (await db.execute(select(Topic))).scalars().all()

    results = []
    for topic in topics:
        summary = await _topic_summary(db, topic)
        if summary["total"] == 0:
            continue
        sentiment = await analytics.get_topic_sentiment(db, topic)
        trend = await analytics.compute_topic_trend(db, topic)
        results.append(
            TrendingTopicOut(
                id=topic.id,
                slug=topic.slug,
                title=topic.name,
                category=topic.category,
                conversation_count=summary["total"],
                sentiment_negative_pct=sentiment["percentages"]["negative"],
                trend_status=trend["status"],
                updated_minutes_ago=summary["updated_minutes_ago"],
                data_mode=settings.DATA_MODE,
            )
        )

    results.sort(key=lambda r: r.conversation_count, reverse=True)
    return results


@router.get("/stories", response_model=list[StoryOut])
async def get_stories(db: AsyncSession = Depends(get_db)):
    topics = (await db.execute(select(Topic))).scalars().all()
    results = []
    for topic in topics:
        summary = await _topic_summary(db, topic)
        if summary["total"] == 0:
            continue
        results.append(
            StoryOut(
                id=topic.id,
                slug=topic.slug,
                title=topic.name,
                category=topic.category,
                summary=topic.description,
                conversation_count=summary["total"],
                updated_minutes_ago=summary["updated_minutes_ago"],
            )
        )
    results.sort(key=lambda r: r.updated_minutes_ago)
    return results


@router.get("/categories", response_model=list[CategoryOut])
async def get_categories(db: AsyncSession = Depends(get_db)):
    rows = (
        await db.execute(select(Topic.category, func.count()).group_by(Topic.category))
    ).all()
    return [CategoryOut(name=cat, slug=cat.lower().replace(" & ", "-").replace(" ", "-"), topic_count=cnt) for cat, cnt in rows]
