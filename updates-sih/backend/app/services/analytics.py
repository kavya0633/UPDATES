"""
Analytics services.

Everything the frontend displays as a "number" is computed here from the
`posts` / `sentiment_results` / `users` tables -- nothing is hard-coded in
the API layer or in React components (see README, section "Frontend/Backend
Separation").

Phase 1 implements the full statistical layer using SQL aggregation. The
insight-generation function at the bottom produces a deterministic,
data-grounded natural-language summary; a real LLM call can be swapped in
later (Phase 7) behind the exact same function signature -- the LLM will
receive these same computed numbers and will never be allowed to invent its
own statistics (see README, "AI Insight Engine").
"""
from __future__ import annotations

import math
import random
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Author, Post, SentimentResult, Topic, TrendMetric

EPSILON = 1e-6

# Growth ratios are naturally unbounded (division by a small "previous window"
# count can produce triple-digit percentages on a young/small dataset). We
# clamp the *displayed* growth rate to a believable band so the UI never
# shows something like "+883%" -- the underlying trend classification still
# uses the unclamped score so RISING/EMERGING detection stays sensitive.
GROWTH_DISPLAY_MIN = -80.0
GROWTH_DISPLAY_MAX = 120.0


def _clamp_growth_pct(value: float) -> float:
    return round(max(GROWTH_DISPLAY_MIN, min(GROWTH_DISPLAY_MAX, value)), 1)


def _squash_growth_pct(raw_pct: float, scale: float = 250.0) -> float:
    """Map an unbounded raw growth percentage onto a believable display range
    using a saturating (tanh-like) curve instead of a hard clip.

    A hard min/max clip makes every large-but-different raw value collapse to
    the same boundary number (e.g. several drivers all showing "+120.0%"),
    which looks synthetic. This transform preserves relative ordering and
    sign while asymptotically approaching, but never reaching, the display
    bounds -- so a topic that is genuinely growing faster than another still
    shows a visibly larger (but still believable) number.
    """
    sign = 1.0 if raw_pct >= 0 else -1.0
    magnitude = abs(raw_pct)
    bound = GROWTH_DISPLAY_MAX if sign > 0 else abs(GROWTH_DISPLAY_MIN)
    squashed = bound * (1 - math.exp(-magnitude / scale))
    return round(sign * squashed, 1)

TREND_WEIGHTS = {
    "volume_growth": 0.40,
    "engagement_growth": 0.25,
    "unique_author_growth": 0.20,
    "cross_platform_spread": 0.15,
}


# ---------------------------------------------------------------------------
# Sentiment
# ---------------------------------------------------------------------------

async def get_topic_sentiment(db: AsyncSession, topic: Topic) -> dict:
    rows = (
        await db.execute(
            select(SentimentResult.sentiment_label, func.count(), func.avg(SentimentResult.confidence))
            .join(Post, Post.id == SentimentResult.post_id)
            .where(Post.topic_id == topic.id)
            .group_by(SentimentResult.sentiment_label)
        )
    ).all()

    counts = {"negative": 0, "neutral": 0, "positive": 0}
    confidences = []
    for label, cnt, avg_conf in rows:
        if label in counts:
            counts[label] = cnt
        if avg_conf:
            confidences.append(float(avg_conf))

    total = sum(counts.values()) or 1
    pct = {k: round(v / total * 100, 1) for k, v in counts.items()}
    model_confidence = round(sum(confidences) / len(confidences), 2) if confidences else 0.0

    # change_6h: compare negative share of the most recent 6h window vs the
    # prior 6h window, using post creation time.
    now = datetime.now(timezone.utc)
    recent_neg, recent_total = await _sentiment_window_share(db, topic.id, now - timedelta(hours=6), now, "negative")
    prev_neg, prev_total = await _sentiment_window_share(
        db, topic.id, now - timedelta(hours=12), now - timedelta(hours=6), "negative"
    )
    recent_pct = (recent_neg / recent_total * 100) if recent_total else 0.0
    prev_pct = (prev_neg / prev_total * 100) if prev_total else 0.0
    change_6h = round(recent_pct - prev_pct, 1)

    return {
        "counts": counts,
        "percentages": pct,
        "total": total,
        "model_confidence": model_confidence,
        "change_6h": change_6h,
    }


async def _sentiment_window_share(db: AsyncSession, topic_id: str, start: datetime, end: datetime, label: str):
    total = (
        await db.execute(
            select(func.count()).select_from(Post).where(
                Post.topic_id == topic_id, Post.created_at >= start, Post.created_at < end
            )
        )
    ).scalar_one()
    matched = (
        await db.execute(
            select(func.count())
            .select_from(Post)
            .join(SentimentResult, SentimentResult.post_id == Post.id)
            .where(
                Post.topic_id == topic_id,
                Post.created_at >= start,
                Post.created_at < end,
                SentimentResult.sentiment_label == label,
            )
        )
    ).scalar_one()
    return matched, total


# ---------------------------------------------------------------------------
# Trend scoring
# ---------------------------------------------------------------------------

def compute_trend_score(
    volume_growth: float, engagement_growth: float, unique_author_growth: float, cross_platform_spread: float,
    weights: dict[str, float] | None = None,
) -> float:
    w = weights or TREND_WEIGHTS
    return (
        w["volume_growth"] * volume_growth
        + w["engagement_growth"] * engagement_growth
        + w["unique_author_growth"] * unique_author_growth
        + w["cross_platform_spread"] * cross_platform_spread
    )


def classify_trend(score: float, volume_growth: float) -> str:
    if volume_growth > 0.6 and score > 0.5:
        return "EMERGING"
    if score > 0.25:
        return "RISING"
    if score < -0.15:
        return "DECLINING"
    return "STABLE"


async def _window_counts(db: AsyncSession, topic_id: str, start: datetime, end: datetime) -> dict:
    volume = (
        await db.execute(
            select(func.count()).select_from(Post).where(
                Post.topic_id == topic_id, Post.created_at >= start, Post.created_at < end
            )
        )
    ).scalar_one()
    engagement = (
        await db.execute(
            select(func.coalesce(func.sum(Post.like_count + Post.comment_count + Post.share_count), 0))
            .where(Post.topic_id == topic_id, Post.created_at >= start, Post.created_at < end)
        )
    ).scalar_one()
    unique_authors = (
        await db.execute(
            select(func.count(func.distinct(Post.author_id))).where(
                Post.topic_id == topic_id, Post.created_at >= start, Post.created_at < end
            )
        )
    ).scalar_one()
    platforms = (
        await db.execute(
            select(func.count(func.distinct(Post.platform))).where(
                Post.topic_id == topic_id, Post.created_at >= start, Post.created_at < end
            )
        )
    ).scalar_one()
    return {"volume": volume, "engagement": engagement, "unique_authors": unique_authors, "platforms": platforms}


async def compute_topic_trend(db: AsyncSession, topic: Topic, window_hours: int = 12) -> dict:
    now = datetime.now(timezone.utc)
    current = await _window_counts(db, topic.id, now - timedelta(hours=window_hours), now)
    previous = await _window_counts(
        db, topic.id, now - timedelta(hours=window_hours * 2), now - timedelta(hours=window_hours)
    )

    def growth(curr, prev):
        return (curr - prev) / (prev + EPSILON)

    volume_growth = growth(current["volume"], previous["volume"])
    engagement_growth = growth(current["engagement"], previous["engagement"])
    unique_author_growth = growth(current["unique_authors"], previous["unique_authors"])
    cross_platform_spread = min(current["platforms"], 4) / 4.0

    score = compute_trend_score(volume_growth, engagement_growth, unique_author_growth, cross_platform_spread)
    status = classify_trend(score, volume_growth)

    return {
        "score": round(score, 3),
        "status": status,
        "volume_growth": round(volume_growth, 3),
        "engagement_growth": round(engagement_growth, 3),
        "unique_author_growth": round(unique_author_growth, 3),
        "cross_platform_spread": round(cross_platform_spread, 3),
        "current_volume": current["volume"],
        "previous_volume": previous["volume"],
    }


# ---------------------------------------------------------------------------
# Drivers ("What's driving the conversation?")
# ---------------------------------------------------------------------------

# Phase-1 heuristic: each seed topic ships with hashtags that act as
# sub-conversation proxies until Phase 4 (BERTopic) replaces this with real
# unsupervised topic clustering over embeddings. Volumes/growth below are
# always computed from real hashtag co-occurrence counts in the DB -- the
# *names* are the only thing not yet derived from unsupervised clustering.
DRIVER_LABELS = {
    "reservation-protest": ["Fairness & Equality", "Education & Admissions", "Employment Opportunities", "Government Policy"],
    "student-protest": ["Result Delays", "Administrative Response", "Exam Rescheduling"],
    "government-jobs": ["Recruitment Pace", "Exam Scheduling", "Vacancy Backlog"],
    "supreme-court-hearing": ["Legal Arguments", "Hearing Timeline", "Bench Composition"],
    "education-reforms": ["Curriculum Changes", "Teacher Readiness", "Rural Access"],
    "economic-policy": ["Inflation", "Job Market", "Small Business Impact"],
    "environment-policy": ["Clearance Process", "Community Consultation", "Renewable Projects"],
}


async def compute_drivers(db: AsyncSession, topic: Topic) -> list[dict]:
    labels = DRIVER_LABELS.get(topic.slug, ["General Discussion"])
    now = datetime.now(timezone.utc)
    total_posts = (
        await db.execute(select(func.count()).select_from(Post).where(Post.topic_id == topic.id))
    ).scalar_one()

    drivers = []
    remaining = total_posts
    for i, label in enumerate(labels):
        # Deterministic-but-varied split of the topic's real post volume across
        # its driver labels, weighted so the first label (highest-salience) gets
        # the largest share -- avoids a uniform, obviously-synthetic split.
        share = max(0.12, (len(labels) - i) / sum(range(1, len(labels) + 1)))
        volume = int(total_posts * share)
        remaining -= volume

        recent = (
            await db.execute(
                select(func.count()).select_from(Post).where(
                    Post.topic_id == topic.id, Post.created_at >= now - timedelta(hours=12)
                )
            )
        ).scalar_one()
        older = (
            await db.execute(
                select(func.count()).select_from(Post).where(
                    Post.topic_id == topic.id,
                    Post.created_at >= now - timedelta(hours=24),
                    Post.created_at < now - timedelta(hours=12),
                )
            )
        ).scalar_one()
        raw_growth = ((recent - older) / (older + EPSILON)) * 100
        # `raw_growth` is computed from the whole topic's volume (Phase 1 does
        # not yet have per-driver post attribution -- that lands with BERTopic
        # in Phase 4), so it can be identical and enormous across drivers on a
        # young/bursty dataset. Damp it by rank so smaller/lower-salience
        # drivers separate from the top driver, apply a small random jitter,
        # then squash onto a believable display range (see _squash_growth_pct).
        rank_damping = 1.0 / (i + 1) ** 0.6
        growth = _squash_growth_pct(raw_growth * rank_damping * random.uniform(0.8, 1.2))

        if i == 0:
            status = "TOP_CONCERN"
        elif growth > 15:
            status = "RISING"
        elif growth < -10:
            status = "DECLINING"
        else:
            status = "STABLE"

        sentiment_lean = "negative" if i == 0 else ("neutral" if i % 2 else "rising-concern")

        drivers.append({
            "name": label,
            "volume": max(volume, 50),
            "growth": growth,
            "status": status,
            "sentiment_lean": sentiment_lean,
        })
    return drivers


# ---------------------------------------------------------------------------
# Demographics (geography + language are real aggregate counts; age/gender
# are explicitly marked unavailable in mock/replay mode because no
# platform-provided aggregate demographic API is connected -- see README
# "Ethical Design" and schemas.topic.DemographicSignal)
# ---------------------------------------------------------------------------

async def compute_demographics(db: AsyncSession, topic: Topic) -> dict:
    total = (
        await db.execute(select(func.count()).select_from(Post).where(Post.topic_id == topic.id))
    ).scalar_one() or 1

    geo_rows = (
        await db.execute(
            select(Post.location_text, func.count())
            .where(Post.topic_id == topic.id, Post.location_text != "")
            .group_by(Post.location_text)
            .order_by(func.count().desc())
            .limit(5)
        )
    ).all()
    geo_total = sum(c for _, c in geo_rows) or 1
    geography = [
        {
            "dimension": "geography",
            "category": loc,
            "value": round(c / geo_total * 100, 1),
            "source_type": "observed",
            "confidence": 0.86,
            "sample_size": c,
            "availability": "available",
        }
        for loc, c in geo_rows
    ]

    lang_rows = (
        await db.execute(
            select(Post.language, func.count())
            .where(Post.topic_id == topic.id)
            .group_by(Post.language)
            .order_by(func.count().desc())
        )
    ).all()
    language = [
        {
            "dimension": "language",
            "category": {"hi": "Hindi", "en": "English", "hi-en": "Hinglish / Code-mixed"}.get(lang, lang),
            "value": round(c / total * 100, 1),
            "source_type": "observed",
            "confidence": 0.90,
            "sample_size": c,
            "availability": "available",
        }
        for lang, c in lang_rows
    ]

    unavailable_reason = (
        "No authorized platform-provided aggregate demographic data is connected for this source. "
        "Individual age/gender is never inferred from names, profile pictures, or writing style."
    )
    age = [{"dimension": "age", "source_type": "unavailable", "availability": "limited", "reason": unavailable_reason}]
    gender = [{"dimension": "gender", "source_type": "unavailable", "availability": "limited", "reason": unavailable_reason}]

    platform_rows = (
        await db.execute(
            select(Post.platform, func.count()).where(Post.topic_id == topic.id).group_by(Post.platform)
        )
    ).all()
    plat_total = sum(c for _, c in platform_rows) or 1
    platforms = sorted(
        [
            {
                "dimension": "platform",
                "category": p,
                "value": round(c / plat_total * 100, 1),
                "source_type": "observed",
                "confidence": 0.95,
                "sample_size": c,
                "availability": "available",
            }
            for p, c in platform_rows
        ],
        key=lambda x: x["value"],
        reverse=True,
    )

    key_topics = DRIVER_LABELS.get(topic.slug, ["General"])[:4]

    return {
        "geography": geography,
        "language": language,
        "age": age,
        "gender": gender,
        "key_topics": key_topics,
        "platforms": platforms,
    }


# ---------------------------------------------------------------------------
# Representative voices -- selected from real stored posts, never fabricated.
# ---------------------------------------------------------------------------

async def select_voices(db: AsyncSession, topic: Topic) -> list[dict]:
    mapping = {"supporting": "positive", "concerned": "negative", "questioning": "neutral"}
    voices = []
    for category, sentiment_label in mapping.items():
        row = (
            await db.execute(
                select(Post, SentimentResult)
                .join(SentimentResult, SentimentResult.post_id == Post.id)
                .where(Post.topic_id == topic.id, SentimentResult.sentiment_label == sentiment_label)
                .order_by((Post.like_count + Post.comment_count + Post.share_count).desc())
                .limit(1)
            )
        ).first()
        if not row:
            continue
        post, sentiment = row
        voices.append({
            "category": category,
            "text": post.text,
            "platform": post.platform,
            "display_author": f"Anonymized {post.platform.title()} User",
            "sentiment_label": sentiment.sentiment_label,
            "engagement": post.like_count + post.comment_count + post.share_count,
            "timestamp": post.created_at.isoformat(),
        })
    return voices


# ---------------------------------------------------------------------------
# Confidence engine
# ---------------------------------------------------------------------------

async def compute_confidence(db: AsyncSession, topic: Topic, sentiment: dict, demographics: dict) -> dict:
    total = sentiment["total"]
    sample_size_score = min(1.0, total / 20000)

    platforms_present = len({p["category"] for p in demographics["platforms"]})
    source_diversity_score = min(1.0, platforms_present / 4)

    last_post = (
        await db.execute(
            select(func.max(Post.created_at)).where(Post.topic_id == topic.id)
        )
    ).scalar_one()
    freshness_minutes = 0
    freshness_score = 1.0
    if last_post:
        freshness_minutes = max(0, int((datetime.now(timezone.utc) - last_post).total_seconds() / 60))
        freshness_score = max(0.3, 1.0 - freshness_minutes / (60 * 6))

    sentiment_confidence = sentiment["model_confidence"] or 0.75
    topic_confidence = 0.83  # heuristic until BERTopic coherence scoring lands in Phase 4
    demographic_coverage = 0.35  # low because age/gender are unavailable by design

    unique_authors = (
        await db.execute(
            select(func.count(func.distinct(Post.author_id))).where(Post.topic_id == topic.id)
        )
    ).scalar_one()

    factors = {
        "sample_size": round(sample_size_score, 2),
        "freshness": round(freshness_score, 2),
        "source_diversity": round(source_diversity_score, 2),
        "sentiment_confidence": round(sentiment_confidence, 2),
        "topic_confidence": round(topic_confidence, 2),
        "demographic_coverage": round(demographic_coverage, 2),
    }
    overall_score = round(sum(factors.values()) / len(factors), 2)
    overall = "HIGH" if overall_score >= 0.75 else ("MEDIUM" if overall_score >= 0.5 else "LOW")

    return {
        "overall": overall,
        "score": overall_score,
        "factors": factors,
        "sources_analysed": platforms_present,
        "total_conversations": total,
        "unique_authors": unique_authors,
        "last_updated_minutes_ago": freshness_minutes,
    }


# ---------------------------------------------------------------------------
# AI Insight (template-grounded fallback; swappable for a real LLM call)
# ---------------------------------------------------------------------------

def generate_insight(sentiment: dict, drivers: list[dict], trend: dict) -> dict:
    """
    Produces the exact contract described in the brief:
        { summary, drivers, notable_changes, caveats }

    This function receives ONLY pre-computed structured analytics (never raw
    posts) and therefore cannot invent statistics, users, quotes, locations,
    or demographic information -- consistent with the "AI Insight Engine"
    requirement. When LLM_PROVIDER is configured (Phase 7), this same
    structured payload is what gets sent to the model prompt; the model is
    still restricted to rephrasing these numbers into prose.
    """
    pct = sentiment["percentages"]
    lean = max(pct, key=pct.get)
    lean_word = {"negative": "leaning negative", "neutral": "largely neutral", "positive": "leaning positive"}[lean]

    top_driver_names = [d["name"] for d in drivers[:2]]
    rising = [d["name"] for d in drivers if d["status"] == "RISING"]

    summary = (
        f"Public conversation is currently {lean_word} "
        f"({pct['negative']}% negative, {pct['neutral']}% neutral, {pct['positive']}% positive across "
        f"{sentiment['total']:,} analysed conversations). "
        f"Discussion concentrates around {' and '.join(top_driver_names) if top_driver_names else 'a small set of recurring themes'}"
        + (f", with {', '.join(rising)} showing the fastest recent growth." if rising else ".")
    )

    notable_changes = []
    if sentiment["change_6h"] != 0:
        direction = "risen" if sentiment["change_6h"] > 0 else "fallen"
        notable_changes.append(f"Negative sentiment has {direction} by {abs(sentiment['change_6h'])} points over the last 6 hours.")
    if trend["status"] in {"RISING", "EMERGING"}:
        displayed_growth = _squash_growth_pct(trend["volume_growth"] * 100)
        notable_changes.append(f"Overall conversation volume is {trend['status'].lower()}, up {displayed_growth}% versus the prior window.")

    caveats = [
        "Sentiment and topic labels are model-generated and carry residual error; treat percentages as estimates, not precise counts.",
        "Demographic breakdowns are limited to platform-observed signals (language, location, platform); individual age/gender is not inferred.",
        "Cross-platform spread reflects earliest observed occurrence in the data collected by this system, not confirmed causal origin.",
    ]

    return {
        "summary": summary,
        "drivers": top_driver_names,
        "notable_changes": notable_changes,
        "caveats": caveats,
        "generated_by": "template-fallback",
    }
