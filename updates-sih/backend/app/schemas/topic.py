"""Pydantic response contracts. These are the exact JSON shapes the frontend consumes."""
from __future__ import annotations

from pydantic import BaseModel, Field


class TrendingTopicOut(BaseModel):
    id: str
    slug: str
    title: str
    category: str
    conversation_count: int
    sentiment_negative_pct: float
    trend_status: str
    updated_minutes_ago: int
    data_mode: str


class StoryOut(BaseModel):
    id: str
    slug: str
    title: str
    category: str
    summary: str
    conversation_count: int
    updated_minutes_ago: int


class CategoryOut(BaseModel):
    name: str
    slug: str
    topic_count: int


class TopicOverviewOut(BaseModel):
    id: str
    slug: str
    title: str
    subtitle: str
    category: str
    is_live: bool
    total_conversations: int
    updated_minutes_ago: int
    data_mode: str


class SentimentBucket(BaseModel):
    percentage: float
    count: int


class TopicSentimentOut(BaseModel):
    model_config = {"protected_namespaces": ()}

    negative: SentimentBucket
    neutral: SentimentBucket
    positive: SentimentBucket
    change_6h: float
    model_confidence: float
    model_name: str
    model_version: str


class TopicInsightOut(BaseModel):
    summary: str
    drivers: list[str]
    notable_changes: list[str]
    caveats: list[str]
    generated_by: str  # "llm" | "template-fallback"


class DemographicSignal(BaseModel):
    dimension: str
    category: str | None = None
    value: float | None = None
    source_type: str  # observed | platform_aggregate | inferred | unavailable
    confidence: float | None = None
    sample_size: int | None = None
    availability: str = "available"  # available | limited
    reason: str | None = None


class TopicDemographicsOut(BaseModel):
    geography: list[DemographicSignal]
    language: list[DemographicSignal]
    age: list[DemographicSignal]
    gender: list[DemographicSignal]
    key_topics: list[str]
    platforms: list[DemographicSignal]


class DriverOut(BaseModel):
    name: str
    volume: int
    growth: float
    status: str  # TOP_CONCERN | RISING | STABLE | DECLINING | EMERGING
    sentiment_lean: str


class TopicDriversOut(BaseModel):
    topics: list[DriverOut]


class PlatformShare(BaseModel):
    platform: str
    percentage: float
    conversation_count: int
    leading: bool = False


class TopicPlatformsOut(BaseModel):
    platforms: list[PlatformShare]


class VoiceOut(BaseModel):
    category: str  # supporting | concerned | questioning
    text: str
    platform: str
    display_author: str
    sentiment_label: str
    engagement: int
    timestamp: str


class TopicVoicesOut(BaseModel):
    voices: list[VoiceOut]


class ConfidenceFactor(BaseModel):
    name: str
    score: float
    explanation: str


class TopicConfidenceOut(BaseModel):
    overall: str  # HIGH | MEDIUM | LOW
    score: float
    sources_analysed: int
    total_conversations: int
    unique_authors: int
    last_updated_minutes_ago: int
    sentiment_confidence: float
    topic_confidence: float
    demographic_coverage: float
    factors: list[ConfidenceFactor]


class DataSourceStatusOut(BaseModel):
    platform: str
    status: str
    source_type: str
    records_collected: int
