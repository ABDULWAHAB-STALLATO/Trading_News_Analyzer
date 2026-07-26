import json
import asyncio
import logging
from datetime import datetime
from fastapi import APIRouter
from app.core.cache import cache_get, cache_set
from app.services.fred_service import fred_service
from app.services.gnews_service import gnews_service
from app.services.twelvedata_service import twelvedata_service
from app.services.market_data import market_data_service
from app.services.news_service import news_service

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/realtime", tags=["Real-Time Data"])


@router.get("/prices")
async def get_realtime_prices():
    try:
        cached = await cache_get("rt:prices")
        if cached:
            return json.loads(cached)

        async def _try_gold():
            sources = []
            if twelvedata_service.is_available:
                sources.append(twelvedata_service.get_gold())
            sources.append(market_data_service.fetch_gold_price())
            results = await asyncio.gather(*sources, return_exceptions=True)
            for r in results:
                if isinstance(r, dict) and r.get("current_price"):
                    return r
            return {}

        async def _try_us100():
            sources = []
            if twelvedata_service.is_available:
                sources.append(twelvedata_service.get_us100())
            sources.append(market_data_service.fetch_us100_data())
            results = await asyncio.gather(*sources, return_exceptions=True)
            for r in results:
                if isinstance(r, dict) and r.get("current_price"):
                    return r
            return {}

        gold, us100 = await asyncio.gather(_try_gold(), _try_us100())

        result = {
            "generated_at": datetime.utcnow().isoformat(),
            "gold": gold or {},
            "us100": us100 or {},
            "source": "multi-source",
        }
        await cache_set("rt:prices", json.dumps(result, default=str), ttl=5)
        return result
    except Exception as e:
        logger.error(f"get_realtime_prices failed: {e}")
        return {"error": str(e), "gold": {}, "us100": {}}


@router.get("/forex")
async def get_realtime_forex():
    try:
        if twelvedata_service.is_available:
            rates = await twelvedata_service.get_forex_pairs()
            return {"available": True, "rates": rates, "source": "twelvedata"}
        return {"available": False, "message": "TwelveData not configured"}
    except Exception as e:
        return {"available": False, "error": str(e)}


@router.get("/social-sentiment")
async def get_social_sentiment():
    try:
        from app.services import twikit_service
        return await twikit_service.get_social_sentiment()
    except Exception as e:
        logger.error(f"get_social_sentiment failed: {e}")
        return {"available": False, "error": str(e)}


@router.get("/trump-tweets")
async def get_trump_tweets():
    try:
        from app.services import twikit_service
        tweets = await twikit_service.get_trump_tweets(5)
        return {"available": True, "tweets": tweets, "source": "twikit"}
    except Exception as e:
        return {"available": False, "error": str(e)}


@router.get("/social/{query}")
async def search_social(query: str):
    try:
        from app.services import twikit_service
        tweets = await twikit_service.search_tweets(query, 10)
        return {"available": True, "query": query, "tweets": tweets, "count": len(tweets)}
    except Exception as e:
        return {"available": False, "error": str(e)}


@router.get("/gnews")
async def get_gnews_news():
    try:
        if not gnews_service.is_available:
            return {"available": False, "message": "GNews API not configured"}
        articles = await gnews_service.get_financial_news(5)
        return {"available": True, "articles": articles, "count": len(articles)}
    except Exception as e:
        return {"available": False, "error": str(e)}


@router.get("/fred/macro")
async def get_fred_macro():
    try:
        if not fred_service.is_available:
            return {"available": False, "message": "FRED API not configured"}
        summary = await fred_service.get_macro_summary()
        return summary
    except Exception as e:
        return {"available": False, "error": str(e)}


@router.get("/fred/{series_id}")
async def get_fred_series(series_id: str):
    try:
        if not fred_service.is_available:
            return {"available": False, "message": "FRED API not configured"}
        data = await fred_service.get_series(series_id)
        if data:
            return {"available": True, **data}
        return {"available": False, "message": f"Series {series_id} not found"}
    except Exception as e:
        return {"available": False, "error": str(e)}
