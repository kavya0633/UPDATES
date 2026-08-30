from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.database import get_db
from app.db.models import Post, Topic
from app.schemas.topic import (
    DemographicSignal,
    DriverOut,
    PlatformShare,
    TopicConfidenceOut,
    ConfidenceFactor,
    TopicDemographicsOut,
    TopicDriversOut,
    TopicInsightOut,
    TopicOverviewOut,
    TopicPlatformsOut,
    TopicSentimentOut,
    TopicVoicesOut,
    SentimentBucket,
    VoiceOut,
)
from app.services import analytics

router = APIRouter(prefix="/topics", tags=["topics"])


def _looks_like_uuid(value: str) -> bool:
    import uuid as _uuid
    try:
        _uuid.UUID(value)
        return True
    except ValueError:
        return False


async def _get_topic_or_404(db: AsyncSession, topic_id: str) -> Topic:
    """Look up a topic by slug (the common case, e.g. 'reservation-protest') or by
    UUID primary key. We deliberately avoid a single OR'd query comparing a
    plain string against the UUID column -- asyncpg tries to cast the RHS of
    every branch to the column's type regardless of which branch matches,
    which raises a DataError for non-UUID slugs."""
    topic = (await db.execute(select(Topic).where(Topic.slug == topic_id))).scalar_one_or_none()
    if not topic and _looks_like_uuid(topic_id):
        topic = (await db.execute(select(Topic).where(Topic.id == topic_id))).scalar_one_or_none()
    if not topic:
        raise HTTPException(status_code=404, detail=f"Topic '{topic_id}' not found")
    return topic


@router.get("/{topic_id}", response_model=TopicOverviewOut)
async def get_topic_overview(topic_id: str, db: AsyncSession = Depends(get_db)):
    topic = await _get_topic_or_404(db, topic_id)
    total = (
        await db.execute(select(func.count()).select_from(Post).where(Post.topic_id == topic.id))
    ).scalar_one()
    last_post = (
        await db.execute(select(func.max(Post.created_at)).where(Post.topic_id == topic.id))
    ).scalar_one()
    updated_minutes_ago = max(0, int((datetime.now(timezone.utc) - last_post).total_seconds() / 60)) if last_post else 0

    return TopicOverviewOut(
        id=topic.id,
        slug=topic.slug,
        title=topic.name,
        subtitle="Public sentiment & conversations analysis",
        category=topic.category,
        is_live=updated_minutes_ago < 30,
        total_conversations=total,
        updated_minutes_ago=updated_minutes_ago,
        data_mode=settings.DATA_MODE,
    )


@router.get("/{topic_id}/sentiment", response_model=TopicSentimentOut)
async def get_topic_sentiment(topic_id: str, db: AsyncSession = Depends(get_db)):
    topic = await _get_topic_or_404(db, topic_id)
    s = await analytics.get_topic_sentiment(db, topic)
    return TopicSentimentOut(
        negative=SentimentBucket(percentage=s["percentages"]["negative"], count=s["counts"]["negative"]),
        neutral=SentimentBucket(percentage=s["percentages"]["neutral"], count=s["counts"]["neutral"]),
        positive=SentimentBucket(percentage=s["percentages"]["positive"], count=s["counts"]["positive"]),
        change_6h=s["change_6h"],
        model_confidence=s["model_confidence"],
        model_name="mock-sentiment-seed",
        model_version="0.1",
    )


@router.get("/{topic_id}/insight", response_model=TopicInsightOut)
async def get_topic_insight(topic_id: str, db: AsyncSession = Depends(get_db)):
    topic = await _get_topic_or_404(db, topic_id)
    sentiment = await analytics.get_topic_sentiment(db, topic)
    drivers = await analytics.compute_drivers(db, topic)
    trend = await analytics.compute_topic_trend(db, topic)
    insight = analytics.generate_insight(sentiment, drivers, trend)
    return TopicInsightOut(**insight)


@router.get("/{topic_id}/demographics", response_model=TopicDemographicsOut)
async def get_topic_demographics(topic_id: str, db: AsyncSession = Depends(get_db)):
    topic = await _get_topic_or_404(db, topic_id)
    d = await analytics.compute_demographics(db, topic)
    return TopicDemographicsOut(
        geography=[DemographicSignal(**g) for g in d["geography"]],
        language=[DemographicSignal(**l) for l in d["language"]],
        age=[DemographicSignal(**a) for a in d["age"]],
        gender=[DemographicSignal(**g) for g in d["gender"]],
        key_topics=d["key_topics"],
        platforms=[DemographicSignal(**p) for p in d["platforms"]],
    )


@router.get("/{topic_id}/drivers", response_model=TopicDriversOut)
async def get_topic_drivers(topic_id: str, db: AsyncSession = Depends(get_db)):
    topic = await _get_topic_or_404(db, topic_id)
    drivers = await analytics.compute_drivers(db, topic)
    return TopicDriversOut(topics=[DriverOut(**d) for d in drivers])


@router.get("/{topic_id}/platforms", response_model=TopicPlatformsOut)
async def get_topic_platforms(topic_id: str, db: AsyncSession = Depends(get_db)):
    topic = await _get_topic_or_404(db, topic_id)
    d = await analytics.compute_demographics(db, topic)
    platforms = d["platforms"]
    shares = []
    for i, p in enumerate(platforms):
        shares.append(
            PlatformShare(
                platform=p["category"],
                percentage=p["value"],
                conversation_count=p["sample_size"],
                leading=(i == 0),
            )
        )
    return TopicPlatformsOut(platforms=shares)


@router.get("/{topic_id}/voices", response_model=TopicVoicesOut)
async def get_topic_voices(topic_id: str, db: AsyncSession = Depends(get_db)):
    topic = await _get_topic_or_404(db, topic_id)
    voices = await analytics.select_voices(db, topic)
    return TopicVoicesOut(voices=[VoiceOut(**v) for v in voices])


@router.get("/{topic_id}/confidence", response_model=TopicConfidenceOut)
async def get_topic_confidence(topic_id: str, db: AsyncSession = Depends(get_db)):
    topic = await _get_topic_or_404(db, topic_id)
    sentiment = await analytics.get_topic_sentiment(db, topic)
    demographics = await analytics.compute_demographics(db, topic)
    c = await analytics.compute_confidence(db, topic, sentiment, demographics)
    return TopicConfidenceOut(
        overall=c["overall"],
        score=c["score"],
        sources_analysed=c["sources_analysed"],
        total_conversations=c["total_conversations"],
        unique_authors=c["unique_authors"],
        last_updated_minutes_ago=c["last_updated_minutes_ago"],
        sentiment_confidence=c["factors"]["sentiment_confidence"],
        topic_confidence=c["factors"]["topic_confidence"],
        demographic_coverage=c["factors"]["demographic_coverage"],
        factors=[
            ConfidenceFactor(name=k, score=v, explanation=_factor_explanation(k))
            for k, v in c["factors"].items()
        ],
    )


def _factor_explanation(name: str) -> str:
    return {
        "sample_size": "How many conversations were analysed relative to a statistically comfortable threshold.",
        "freshness": "How recently the most recent conversation in this dataset was collected.",
        "source_diversity": "How many distinct platforms contributed to this analysis.",
        "sentiment_confidence": "Average model confidence across all sentiment predictions for this topic.",
        "topic_confidence": "Heuristic topic-assignment confidence (upgraded to BERTopic coherence in a later phase).",
        "demographic_coverage": "Share of demographic dimensions with authorized, non-inferred data available.",
    }.get(name, "")
