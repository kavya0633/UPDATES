"""
Seed the database with synthetic MOCK-mode data.

Usage (inside the backend container or a local venv with DATABASE_URL set):

    python -m scripts.seed_demo --posts 24000

This populates:
  - users        (synthetic author pool)
  - topics       (the seed topic catalogue)
  - posts        (normalized SocialPost records)
  - sentiment_results (mock-generated sentiment labels/scores, consistent
                        with the text -- a real MuRIL/TweetEval model
                        replaces this generator in Phase 3)
  - data_sources (connectivity status shown on the status page)

Safe to re-run: it wipes and repopulates the demo tables so the dashboard
always reflects a clean, consistent dataset.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import delete, select  # noqa: E402

from app.core.config import settings  # noqa: E402
from app.core.logging import configure_logging, get_logger  # noqa: E402
from app.db.database import AsyncSessionLocal, init_models  # noqa: E402
from app.db.models import Author, DataSource, Post, PostTopic, SentimentResult, Topic  # noqa: E402
from app.services.mock_data import TOPIC_SEEDS, generate_dataset  # noqa: E402

configure_logging()
logger = get_logger("seed_demo")

BATCH_SIZE = 500


async def wipe_demo_tables():
    async with AsyncSessionLocal() as db:
        for model in [SentimentResult, PostTopic, Post, Author, Topic, DataSource]:
            await db.execute(delete(model))
        await db.commit()
    logger.info("Wiped existing demo tables.")


async def seed_topics() -> dict[str, str]:
    slug_to_id = {}
    async with AsyncSessionLocal() as db:
        for seed in TOPIC_SEEDS:
            topic = Topic(
                slug=seed.slug,
                name=seed.name,
                description=seed.description,
                category=seed.category,
                topic_model="mock-seed-v1",
                topic_model_version="0.1",
            )
            db.add(topic)
            await db.flush()
            slug_to_id[seed.slug] = topic.id
        await db.commit()
    logger.info(f"Seeded {len(slug_to_id)} topics.")
    return slug_to_id


async def seed_data_sources():
    async with AsyncSessionLocal() as db:
        for platform, status in settings.platform_status.items():
            db.add(
                DataSource(
                    platform=platform,
                    source_name=platform.title(),
                    source_type=settings.DATA_MODE,
                    status=status,
                    records_collected=0,
                )
            )
        await db.commit()
    logger.info("Seeded data_sources status table.")


async def seed_authors_and_posts(total_posts: int, slug_to_id: dict[str, str]):
    authors, posts = generate_dataset(total_posts=total_posts)
    logger.info(f"Generated {len(authors)} synthetic authors and {len(posts)} synthetic posts in memory.")

    async with AsyncSessionLocal() as db:
        for i in range(0, len(authors), BATCH_SIZE):
            batch = authors[i : i + BATCH_SIZE]
            db.add_all([Author(**a) for a in batch])
            await db.commit()
    logger.info("Inserted authors.")

    inserted = 0
    async with AsyncSessionLocal() as db:
        for i in range(0, len(posts), BATCH_SIZE):
            batch = posts[i : i + BATCH_SIZE]
            for p in batch:
                topic_id = slug_to_id[p.pop("topic_slug")]
                sentiment_scores = p.pop("sentiment_scores")
                sentiment_label = p.pop("sentiment_label")
                post = Post(
                    id=p["id"],
                    platform=p["platform"],
                    platform_post_id=p["platform_post_id"],
                    author_id=p["author_id"],
                    parent_post_id=p["parent_post_id"],
                    conversation_id=p["conversation_id"],
                    text=p["text"],
                    language=p["language"],
                    created_at=p["created_at"],
                    collected_at=p["collected_at"],
                    like_count=p["like_count"],
                    comment_count=p["comment_count"],
                    share_count=p["share_count"],
                    view_count=p["view_count"],
                    url=p["url"],
                    location_text=p["location_text"],
                    latitude=p["latitude"],
                    longitude=p["longitude"],
                    hashtags=p["hashtags"],
                    mentions=p["mentions"],
                    urls=p["urls"],
                    meta=p["meta"],
                    content_hash=p["content_hash"],
                    topic_id=topic_id,
                    topic_probability=1.0,
                )
                db.add(post)
                db.add(
                    SentimentResult(
                        post_id=post.id,
                        model_name="mock-sentiment-seed",
                        model_version="0.1",
                        sentiment_label=sentiment_label,
                        confidence=max(sentiment_scores.values()),
                        negative_score=sentiment_scores["negative"],
                        neutral_score=sentiment_scores["neutral"],
                        positive_score=sentiment_scores["positive"],
                    )
                )
            await db.commit()
            inserted += len(batch)
            if inserted % (BATCH_SIZE * 10) == 0 or inserted == len(posts):
                logger.info(f"Inserted {inserted}/{len(posts)} posts...")


async def main(total_posts: int):
    logger.info(f"Seeding demo data (DATA_MODE={settings.DATA_MODE}, posts={total_posts})")
    await init_models()
    await wipe_demo_tables()
    slug_to_id = await seed_topics()
    await seed_data_sources()
    await seed_authors_and_posts(total_posts, slug_to_id)
    logger.info("Seed complete. The dashboard is ready at http://localhost:3000")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--posts", type=int, default=24000, help="Total number of synthetic posts to generate")
    args = parser.parse_args()
    asyncio.run(main(args.posts))
