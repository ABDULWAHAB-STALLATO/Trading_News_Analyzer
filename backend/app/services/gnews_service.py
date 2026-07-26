import httpx
import logging
from datetime import datetime
from typing import Dict, List, Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

GNEWS_BASE = "https://gnews.io/api/v4"
TIMEOUT = httpx.Timeout(15.0, connect=8.0)

QUERIES = [
    ("gold xauusd precious metal", "gold"),
    ("nasdaq 100 ndx tech stocks", "us100"),
    ("federal reserve fomc interest rate", "fed"),
    ("trump tariff trade war", "trump"),
    ("war conflict sanctions geopolitical", "geopolitics"),
    ("inflation cpi pce", "inflation"),
    ("dollar dxy forex currency", "usd"),
]


class GNewsService:
    def __init__(self):
        self._key = settings.GNEWS_API_KEY
        self._available = bool(self._key)
        self._cache: List[Dict] = []
        self._cache_ts: float = 0
        self._cache_ttl = 300

    @property
    def is_available(self) -> bool:
        return self._available

    async def search(self, query: str, max_results: int = 10) -> List[Dict]:
        if not self._available:
            return []
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT) as client:
                resp = await client.get(f"{GNEWS_BASE}/search", params={
                    "q": query,
                    "token": self._key,
                    "lang": "en",
                    "max": max_results,
                    "sortby": "publishedAt",
                })
                resp.raise_for_status()
                data = resp.json()
                articles = []
                for a in data.get("articles", []):
                    articles.append({
                        "title": a.get("title", ""),
                        "description": a.get("description", ""),
                        "content": a.get("content", ""),
                        "url": a.get("url", ""),
                        "image": a.get("image", ""),
                        "publishedAt": a.get("publishedAt", ""),
                        "source": a.get("source", {}).get("name", ""),
                        "source_url": a.get("source", {}).get("url", ""),
                    })
                return articles
        except Exception as e:
            logger.warning(f"GNews search failed for '{query}': {e}")
            return []

    async def get_financial_news(self, max_per_query: int = 5) -> List[Dict]:
        now = datetime.utcnow().timestamp()
        if self._cache and now - self._cache_ts < self._cache_ttl:
            return self._cache

        all_articles = []
        for query, category in QUERIES:
            articles = await self.search(query, max_per_query)
            for a in articles:
                a["category"] = category
            all_articles.extend(articles)

        seen_urls = set()
        unique = []
        for a in all_articles:
            url = a.get("url", "")
            if url and url not in seen_urls:
                seen_urls.add(url)
                unique.append(a)

        unique.sort(key=lambda x: x.get("publishedAt", ""), reverse=True)
        self._cache = unique
        self._cache_ts = now
        logger.info(f"GNews: fetched {len(unique)} unique articles")
        return unique

    async def get_gold_news(self) -> List[Dict]:
        return await self.search("gold xauusd precious metal safe haven", 10)

    async def get_market_news(self) -> List[Dict]:
        return await self.search("stock market nasdaq s&p 500 trading", 10)


gnews_service = GNewsService()
