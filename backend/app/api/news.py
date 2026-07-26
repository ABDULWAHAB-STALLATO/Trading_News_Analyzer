from fastapi import APIRouter, Query
from typing import Optional
from app.core.cache import cache_get, cache_set
from app.services.news_service import news_service
import json

router = APIRouter(prefix="/news", tags=["News"])


@router.get("/")
async def get_news(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    source: Optional[str] = None,
    search: Optional[str] = None,
    gold_impact: Optional[str] = None,
    affects_gold: Optional[bool] = None,
    affects_us100: Optional[bool] = None,
):
    cached_key = f"news:{page}:{page_size}:{category}:{source}:{search}:{gold_impact}:{affects_gold}:{affects_us100}"
    cached = await cache_get(cached_key)
    if cached:
        return json.loads(cached)

    articles = await news_service.fetch_rss_feeds()

    filtered = articles
    if category:
        filtered = [a for a in filtered if a.get("category") == category]
    if source:
        filtered = [a for a in filtered if source.lower() in a.get("source", "").lower()]
    if search:
        search_lower = search.lower()
        filtered = [a for a in filtered if search_lower in a.get("title", "").lower() or search_lower in (a.get("summary") or "").lower()]
    if gold_impact:
        filtered = [a for a in filtered if a.get("gold_impact") == gold_impact]
    if affects_gold is not None:
        filtered = [a for a in filtered if a.get("affects_gold") == affects_gold]
    if affects_us100 is not None:
        filtered = [a for a in filtered if a.get("affects_us100") == affects_us100]

    filtered.sort(key=lambda x: x.get("published_at", ""), reverse=True)
    total = len(filtered)
    start = (page - 1) * page_size
    end = start + page_size
    paginated = filtered[start:end]

    result = {
        "items": paginated,
        "total": total,
        "page": page,
        "page_size": page_size,
    }

    await cache_set(cached_key, json.dumps(result, default=str), ttl=120)
    return result


@router.get("/breaking")
async def get_breaking_news():
    cached = await cache_get("news:breaking")
    if cached:
        return json.loads(cached)

    articles = await news_service.fetch_rss_feeds()
    breaking = [a for a in articles if a.get("importance", 0) >= 3]
    breaking.sort(key=lambda x: x.get("published_at", ""), reverse=True)

    await cache_set("news:breaking", json.dumps(breaking[:10], default=str), ttl=60)
    return breaking[:10]


@router.get("/categories")
async def get_news_categories():
    return [
        {"key": "Gold", "label": "Gold"},
        {"key": "US100", "label": "US100"},
        {"key": "Fed", "label": "Federal Reserve"},
        {"key": "USD", "label": "US Dollar"},
        {"key": "Trump", "label": "Trump Policy"},
        {"key": "Inflation", "label": "Inflation"},
        {"key": "Bonds", "label": "Bond Yields"},
        {"key": "Geopolitics", "label": "Geopolitics"},
        {"key": "Middle East", "label": "Middle East"},
        {"key": "US Economy", "label": "US Economy"},
        {"key": "China Trade", "label": "China Trade"},
        {"key": "Tech Earnings", "label": "Tech Earnings"},
        {"key": "General", "label": "General"},
    ]


RSS_FEEDS = {
    "Gold": "gold",
    "US100": "us100",
    "Federal Reserve": "fed",
    "US Dollar": "usd",
    "Trump Policy": "trump",
    "US Inflation": "inflation",
    "Bond Yields": "bonds",
    "Tech Earnings": "tech",
    "Geopolitics": "geopolitics",
    "Middle East": "middle_east",
    "US Economy": "economy",
    "China Trade": "china",
}


@router.get("/sources")
async def get_news_sources():
    return list(RSS_FEEDS.keys())
