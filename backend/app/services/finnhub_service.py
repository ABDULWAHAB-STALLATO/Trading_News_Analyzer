import httpx
import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

FINNHUB_BASE = "https://finnhub.io/api/v1"
FINNHUB_WS = "wss://ws.finnhub.io"

_quotes_cache = {}
_quotes_cache_ts = {}
_CACHE_TTL = 5


class FinnhubService:
    def __init__(self):
        self._key = settings.FINNHUB_API_KEY
        self._available = bool(self._key)

    @property
    def is_available(self) -> bool:
        return self._available

    async def _get(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        if not self._available:
            return None
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                p = params or {}
                p["token"] = self._key
                resp = await client.get(f"{FINNHUB_BASE}{endpoint}", params=p)
                resp.raise_for_status()
                return resp.json()
        except Exception as e:
            logger.warning(f"Finnhub API error ({endpoint}): {e}")
            return None

    async def get_quote(self, symbol: str) -> Optional[Dict]:
        now = datetime.utcnow().timestamp()
        cache_key = f"quote:{symbol}"
        if cache_key in _quotes_cache and now - _quotes_cache_ts.get(cache_key, 0) < _CACHE_TTL:
            return _quotes_cache[cache_key]

        data = await self._get("/quote", {"symbol": symbol})
        if data and data.get("c", 0) > 0:
            result = {
                "symbol": symbol,
                "current_price": data.get("c", 0),
                "open": data.get("o", 0),
                "high": data.get("h", 0),
                "low": data.get("l", 0),
                "previous_close": data.get("pc", 0),
                "daily_change": round(data.get("c", 0) - data.get("pc", 0), 2),
                "daily_change_percent": round(((data.get("c", 0) - data.get("pc", 0)) / max(data.get("pc", 1), 1)) * 100, 2),
                "volume": data.get("v", 0),
                "source": "finnhub",
                "fetched_at": datetime.utcnow().isoformat(),
            }
            _quotes_cache[cache_key] = result
            _quotes_cache_ts[cache_key] = now
            return result
        return None

    async def get_gold_price(self) -> Optional[Dict]:
        data = await self.get_quote("OANDA:XAU_USD")
        if data:
            data["symbol"] = "XAUUSD"
            data["name"] = "Gold"
            data["daily_change_pips"] = round(data["daily_change"] / 0.10, 1)
        return data

    async def get_us100(self) -> Optional[Dict]:
        data = await self.get_quote("NDX")
        if not data:
            data = await self.get_quote("QQQ")
        if data:
            data["symbol"] = "US100"
            data["name"] = "NASDAQ 100"
        return data

    async def get_forex_rate(self, symbol: str) -> Optional[Dict]:
        return await self.get_quote(symbol)

    async def get_company_news(self, symbol: str, days_back: int = 1) -> List[Dict]:
        if not self._available:
            return []
        try:
            today = datetime.utcnow().strftime("%Y-%m-%d")
            from datetime import timedelta
            from_date = (datetime.utcnow() - timedelta(days=days_back)).strftime("%Y-%m-%d")
            data = await self._get("/company-news", {
                "symbol": symbol,
                "from": from_date,
                "to": today,
            })
            if isinstance(data, list):
                return [{
                    "category": a.get("category", ""),
                    "datetime": a.get("datetime", 0),
                    "headline": a.get("headline", ""),
                    "id": a.get("id", 0),
                    "image": a.get("image", ""),
                    "related": a.get("related", ""),
                    "source": a.get("source", ""),
                    "summary": a.get("summary", ""),
                    "url": a.get("url", ""),
                } for a in data[:20]]
        except Exception as e:
            logger.warning(f"Finnhub company news failed: {e}")
        return []

    async def get_market_news(self, category: str = "general") -> List[Dict]:
        if not self._available:
            return []
        try:
            data = await self._get("/news", {"category": category})
            if isinstance(data, list):
                return [{
                    "category": a.get("category", ""),
                    "datetime": a.get("datetime", 0),
                    "headline": a.get("headline", ""),
                    "id": a.get("id", 0),
                    "image": a.get("image", ""),
                    "source": a.get("source", ""),
                    "summary": a.get("summary", ""),
                    "url": a.get("url", ""),
                } for a in data[:30]]
        except Exception as e:
            logger.warning(f"Finnhub market news failed: {e}")
        return []

    async def get_forex_rates(self) -> Dict:
        pairs = ["OANDA:EUR_USD", "OANDA:USD_JPY", "OANDA:GBP_USD", "OANDA:USD_CHF", "OANDA:USD_CAD", "OANDA:AUD_USD"]
        results = await asyncio.gather(*[self.get_quote(p) for p in pairs], return_exceptions=True)
        rates = {}
        symbols = ["EUR/USD", "USD/JPY", "GBP/USD", "USD/CHF", "USD/CAD", "AUD/USD"]
        for sym, result in zip(symbols, results):
            if isinstance(result, dict):
                rates[sym] = result
        return rates


finnhub_service = FinnhubService()
