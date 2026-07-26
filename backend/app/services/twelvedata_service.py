import httpx
import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

TWELVEDATA_BASE = "https://api.twelvedata.com"
TIMEOUT = httpx.Timeout(15.0, connect=8.0)

_cache: Dict[str, Dict] = {}
_cache_ts: Dict[str, float] = {}
CACHE_TTL = 10


class TwelveDataService:
    def __init__(self):
        self._key = settings.TWELVEDATA_API_KEY
        self._available = bool(self._key)

    @property
    def is_available(self) -> bool:
        return self._available

    async def get_quote(self, symbol: str) -> Optional[Dict]:
        if not self._available:
            return None
        now = datetime.utcnow().timestamp()
        if symbol in _cache and now - _cache_ts.get(symbol, 0) < CACHE_TTL:
            return _cache[symbol]

        try:
            async with httpx.AsyncClient(timeout=TIMEOUT) as client:
                resp = await client.get(f"{TWELVEDATA_BASE}/quote", params={
                    "symbol": symbol,
                    "apikey": self._key,
                })
                resp.raise_for_status()
                data = resp.json()
                if "code" in data and data["code"] != 200:
                    logger.warning(f"TwelveData error for {symbol}: {data.get('message')}")
                    return None

                result = {
                    "symbol": data.get("symbol", symbol),
                    "name": data.get("name", symbol),
                    "current_price": float(data.get("close", 0)),
                    "open": float(data.get("open", 0)),
                    "high": float(data.get("high", 0)),
                    "low": float(data.get("low", 0)),
                    "previous_close": float(data.get("previous_close", 0)),
                    "daily_change": float(data.get("change", 0)),
                    "daily_change_percent": float(data.get("percent_change", 0).replace("%", "")) if data.get("percent_change") else 0,
                    "volume": int(data.get("volume", 0)),
                    "fifty_two_week_high": float(data.get("fifty_two_week_high", 0)) if data.get("fifty_two_week_high") else None,
                    "fifty_two_week_low": float(data.get("fifty_two_week_low", 0)) if data.get("fifty_two_week_low") else None,
                    "source": "twelvedata",
                    "fetched_at": datetime.utcnow().isoformat(),
                }
                _cache[symbol] = result
                _cache_ts[symbol] = now
                return result
        except Exception as e:
            logger.warning(f"TwelveData quote failed for {symbol}: {e}")
        return None

    async def get_gold(self) -> Optional[Dict]:
        data = await self.get_quote("XAU/USD")
        if data:
            data["symbol"] = "XAUUSD"
            data["daily_change_pips"] = round(data["daily_change"] / 0.10, 1)
        return data

    async def get_us100(self) -> Optional[Dict]:
        data = await self.get_quote("NDX")
        if data:
            data["symbol"] = "US100"
            data["name"] = "NASDAQ 100"
        return data

    async def get_sp500(self) -> Optional[Dict]:
        data = await self.get_quote("SPX")
        if data:
            data["symbol"] = "SPX"
            data["name"] = "S&P 500"
        return data

    async def get_forex_pairs(self) -> Dict:
        pairs = ["EUR/USD", "USD/JPY", "GBP/USD", "USD/CHF", "USD/CAD", "AUD/USD"]
        results = await asyncio.gather(*[self.get_quote(p) for p in pairs], return_exceptions=True)
        rates = {}
        for sym, result in zip(pairs, results):
            if isinstance(result, dict):
                rates[sym] = result
        return rates

    async def get_time_series(self, symbol: str, interval: str = "1day", outputsize: int = 30) -> List[Dict]:
        if not self._available:
            return []
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT) as client:
                resp = await client.get(f"{TWELVEDATA_BASE}/time_series", params={
                    "symbol": symbol,
                    "interval": interval,
                    "outputsize": outputsize,
                    "apikey": self._key,
                })
                resp.raise_for_status()
                data = resp.json()
                values = data.get("values", [])
                return [{
                    "datetime": v.get("datetime", ""),
                    "open": float(v.get("open", 0)),
                    "high": float(v.get("high", 0)),
                    "low": float(v.get("low", 0)),
                    "close": float(v.get("close", 0)),
                    "volume": int(v.get("volume", 0)),
                } for v in values]
        except Exception as e:
            logger.warning(f"TwelveData time series failed for {symbol}: {e}")
        return []


twelvedata_service = TwelveDataService()
