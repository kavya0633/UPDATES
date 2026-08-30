"""
Minimal WebSocket connection manager.

Phase 1 ships a lightweight periodic broadcaster driven directly by the
analytics layer (no Redis Streams yet -- that lands in Phase 8's real-time
ingestion pipeline). The contract seen by the frontend will not change when
the backing transport is upgraded later.
"""
from __future__ import annotations

import asyncio
import json

from fastapi import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self._connections: dict[str, set[WebSocket]] = {}
        self._lock = asyncio.Lock()

    async def connect(self, topic_id: str, ws: WebSocket) -> None:
        await ws.accept()
        async with self._lock:
            self._connections.setdefault(topic_id, set()).add(ws)

    async def disconnect(self, topic_id: str, ws: WebSocket) -> None:
        async with self._lock:
            conns = self._connections.get(topic_id)
            if conns and ws in conns:
                conns.remove(ws)

    async def broadcast(self, topic_id: str, payload: dict) -> None:
        async with self._lock:
            conns = list(self._connections.get(topic_id, set()))
        message = json.dumps(payload)
        for ws in conns:
            try:
                await ws.send_text(message)
            except Exception:
                await self.disconnect(topic_id, ws)


manager = ConnectionManager()
