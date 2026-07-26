import asyncio
import time
import logging
from fastapi import WebSocket, WebSocketDisconnect
from typing import List
from app.services.market_data import market_data_service
from app.services.news_service import news_service

logger = logging.getLogger(__name__)

NEWS_CACHE_TTL = 120
_market_cache = {"data": None, "timestamp": 0}
_news_cache = {"data": None, "timestamp": 0}


async def _get_cached_market_data():
    now = time.time()
    if _market_cache["data"] and now - _market_cache["timestamp"] < 30:
        return _market_cache["data"]
    try:
        data = await market_data_service.fetch_market_overview()
        _market_cache["data"] = data
        _market_cache["timestamp"] = now
        return data
    except Exception as e:
        logger.warning(f"WebSocket market data fetch failed: {e}")
        return _market_cache["data"] or {}


async def _get_cached_news():
    now = time.time()
    if _news_cache["data"] and now - _news_cache["timestamp"] < NEWS_CACHE_TTL:
        return _news_cache["data"]
    try:
        articles = await news_service.fetch_rss_feeds()
        _news_cache["data"] = articles
        _news_cache["timestamp"] = now
        return articles
    except Exception as e:
        logger.warning(f"WebSocket news fetch failed: {e}")
        return _news_cache["data"] or []


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        dead = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                dead.append(connection)
        for d in dead:
            self.disconnect(d)


manager = ConnectionManager()


async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            try:
                all_data = await _get_cached_market_data()
                articles = await _get_cached_news()
                breaking = [a for a in articles if a.get("importance", 0) >= 3][:5]

                await websocket.send_json({
                    "type": "market_update",
                    "data": {
                        "gold": all_data.get("gold", {}),
                        "us100": all_data.get("us100", {}),
                        "market": all_data,
                    },
                })

                if breaking:
                    await websocket.send_json({
                        "type": "breaking_news",
                        "data": breaking,
                    })

                await asyncio.sleep(30)
            except WebSocketDisconnect:
                break
            except Exception as e:
                logger.warning(f"WebSocket cycle error: {e}")
                await asyncio.sleep(5)
    except WebSocketDisconnect:
        pass
    finally:
        manager.disconnect(websocket)
