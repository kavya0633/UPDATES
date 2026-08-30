"""
SQLAlchemy ORM models.

Phase 1 implements the subset of the full canonical schema (see README section
"Database") that is required to drive the homepage + topic analysis page from
real, queryable data instead of hard-coded values. Later phases add:
embeddings (pgvector), graph_edges, network_metrics, demographic_signals,
model_runs -- these are stubbed as comments below so the eventual migration
path is obvious.
"""
from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.database import Base


def _uuid() -> str:
    return str(uuid.uuid4())


class Author(Base):
    """Canonical author/user record, mirrored across platforms.

    Only aggregate / public profile fields are stored. No private data.
    """

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    platform: Mapped[str] = mapped_column(String(32), index=True)
    platform_user_id: Mapped[str] = mapped_column(String(128), index=True)
    username: Mapped[str] = mapped_column(String(128))
    display_name: Mapped[str] = mapped_column(String(256), default="")
    bio: Mapped[str] = mapped_column(Text, default="")
    location_text: Mapped[str] = mapped_column(String(256), default="")
    followers_count: Mapped[int] = mapped_column(Integer, default=0)
    following_count: Mapped[int] = mapped_column(Integer, default=0)
    verified: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    collected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)

    __table_args__ = (UniqueConstraint("platform", "platform_user_id", name="uq_users_platform_user"),)


class Topic(Base):
    """A discovered/labeled conversation topic (e.g. 'reservation-protest')."""

    __tablename__ = "topics"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    slug: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    topic_model: Mapped[str] = mapped_column(String(64), default="mock-seed-v1")
    topic_model_version: Mapped[str] = mapped_column(String(32), default="0.1")
    name: Mapped[str] = mapped_column(String(256))
    description: Mapped[str] = mapped_column(Text, default="")
    category: Mapped[str] = mapped_column(String(64), default="General")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    posts: Mapped[list["PostTopic"]] = relationship(back_populates="topic")


class Post(Base):
    """Canonical normalized SocialPost record."""

    __tablename__ = "posts"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    platform: Mapped[str] = mapped_column(String(32), index=True)
    platform_post_id: Mapped[str] = mapped_column(String(128), index=True)
    author_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("users.id"), nullable=True)
    parent_post_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    conversation_id: Mapped[str | None] = mapped_column(String(128), index=True, nullable=True)

    text: Mapped[str] = mapped_column(Text)
    language: Mapped[str] = mapped_column(String(16), default="und")

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    collected_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)

    like_count: Mapped[int] = mapped_column(Integer, default=0)
    comment_count: Mapped[int] = mapped_column(Integer, default=0)
    share_count: Mapped[int] = mapped_column(Integer, default=0)
    view_count: Mapped[int] = mapped_column(Integer, default=0)

    url: Mapped[str] = mapped_column(String(512), default="")
    location_text: Mapped[str] = mapped_column(String(256), default="")
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)

    hashtags: Mapped[list] = mapped_column(JSON, default=list)
    mentions: Mapped[list] = mapped_column(JSON, default=list)
    urls: Mapped[list] = mapped_column(JSON, default=list)
    meta: Mapped[dict] = mapped_column(JSON, default=dict)

    content_hash: Mapped[str] = mapped_column(String(64), index=True, default="")

    topic_id: Mapped[str | None] = mapped_column(UUID(as_uuid=False), ForeignKey("topics.id"), nullable=True, index=True)
    topic_probability: Mapped[float] = mapped_column(Float, default=0.0)

    __table_args__ = (UniqueConstraint("platform", "platform_post_id", name="uq_posts_platform_post"),)


class PostTopic(Base):
    """Many-to-many association between posts and topics with a probability score."""

    __tablename__ = "post_topics"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    post_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("posts.id"), index=True)
    topic_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("topics.id"), index=True)
    probability: Mapped[float] = mapped_column(Float, default=1.0)

    topic: Mapped["Topic"] = relationship(back_populates="posts")


class SentimentResult(Base):
    """Model-produced sentiment result for a post, with full lineage."""

    __tablename__ = "sentiment_results"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    post_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("posts.id"), index=True)
    model_name: Mapped[str] = mapped_column(String(64))
    model_version: Mapped[str] = mapped_column(String(32))
    sentiment_label: Mapped[str] = mapped_column(String(16))
    confidence: Mapped[float] = mapped_column(Float)
    negative_score: Mapped[float] = mapped_column(Float)
    neutral_score: Mapped[float] = mapped_column(Float)
    positive_score: Mapped[float] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)


class TrendMetric(Base):
    """Pre-aggregated trend scoring window for a topic (see analytics/trends.py)."""

    __tablename__ = "trend_metrics"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    topic_id: Mapped[str] = mapped_column(UUID(as_uuid=False), ForeignKey("topics.id"), index=True)
    window_start: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    window_end: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    mention_count: Mapped[int] = mapped_column(Integer, default=0)
    unique_authors: Mapped[int] = mapped_column(Integer, default=0)
    engagement_count: Mapped[int] = mapped_column(Integer, default=0)
    growth_rate: Mapped[float] = mapped_column(Float, default=0.0)
    velocity_score: Mapped[float] = mapped_column(Float, default=0.0)
    cross_platform: Mapped[int] = mapped_column(Integer, default=1)
    trend_status: Mapped[str] = mapped_column(String(16), default="STABLE")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)


class DataSource(Base):
    """Connectivity/health status of each ingestion source, shown on the status page."""

    __tablename__ = "data_sources"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True, default=_uuid)
    platform: Mapped[str] = mapped_column(String(32), unique=True)
    source_name: Mapped[str] = mapped_column(String(64))
    source_type: Mapped[str] = mapped_column(String(16), default="mock")  # mock | replay | live
    status: Mapped[str] = mapped_column(String(16), default="CONNECTED")
    last_success: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_error: Mapped[str] = mapped_column(Text, default="")
    records_collected: Mapped[int] = mapped_column(Integer, default=0)


# ---------------------------------------------------------------------------
# NOT YET IMPLEMENTED (planned for later phases -- documented here so the
# eventual schema migration is a superset of what exists today):
#
#   embeddings           -> Phase 4 (pgvector column, BERTopic pipeline)
#   graph_edges          -> Phase 6 (NetworkX / Cytoscape.js network page)
#   network_metrics      -> Phase 6
#   demographic_signals  -> Phase 3/5 (platform-aggregate demographics only)
#   model_runs           -> Phase 3 (ML lineage/audit table)
# ---------------------------------------------------------------------------
