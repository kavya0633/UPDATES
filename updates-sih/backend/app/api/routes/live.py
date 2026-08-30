import asyncio

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import Topic
from app.services import analytics
from app.websocket.manager import manager

router = APIRouter(tags=["live"])


@router.websocket("/ws/topics/{topic_id}")
async def topic_live_updates(websocket: WebSocket, topic_id: str):
    await manager.connect(topic_id, websocket)
    try:
        while True:
            async with AsyncSessionLocal() as db:
                topic = (
                    await db.execute(select(Topic).where(Topic.slug == topic_id))
                ).scalar_one_or_none()
                if topic:
                    sentiment = await analytics.get_topic_sentiment(db, topic)
                    await manager.broadcast(
                        topic_id,
                        {
                            "type": "sentiment_update",
                            "topic_id": topic_id,
                            "total_conversations": sentiment["total"],
                            "negative_pct": sentiment["percentages"]["negative"],
                            "neutral_pct": sentiment["percentages"]["neutral"],
                            "positive_pct": sentiment["percentages"]["positive"],
                        },
                    )
            # Client can also just send "ping" -- we don't require it.
            await asyncio.sleep(15)
    except WebSocketDisconnect:
        await manager.disconnect(topic_id, websocket)
