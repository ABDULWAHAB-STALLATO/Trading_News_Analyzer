import httpx
import asyncio
import logging
from datetime import datetime
from typing import Dict, List

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
}

TIMEOUT = httpx.Timeout(20.0, connect=10.0)

INTERVAL_MAP = {
    "1m": {"interval": "1m", "range": "5d"},
    "5m": {"interval": "5m", "range": "5d"},
    "1h": {"interval": "1h", "range": "5d"},
    "1d": {"interval": "1d", "range": "3mo"},
    "1w": {"interval": "1wk", "range": "1y"},
}

GOLD_PIP = 0.10


class MarketDataError(Exception):
    pass


def format_pips(price_change: float, pip_value: float = GOLD_PIP) -> float:
    return round(price_change / pip_value, 1)


def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(timeout=TIMEOUT, headers=HEADERS, verify=False)


class MarketDataService:
    async def fetch_gold_price(self) -> Dict:
        async with _client() as client:
            try:
                price_resp, hist_resp = await asyncio.gather(
                    client.get("https://api.gold-api.com/price/XAU"),
                    client.get(
                        "https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X",
                        params={"interval": "1d", "range": "5d"},
                    ),
                )
                price_resp.raise_for_status()
                data = price_resp.json()
                price = data.get("price", 0)
                if not price or price <= 0:
                    raise MarketDataError("Gold API returned invalid price")

                prev_close = price
                today_open = price
                day_high = price
                day_low = price

                try:
                    hist_data = hist_resp.json()
                    result = hist_data["chart"]["result"][0]
                    meta = result["meta"]
                    quotes = result["indicators"]["quote"][0]
                    prev_close = meta.get("chartPreviousClose", price)
                    opens = [o for o in quotes.get("open", []) if o is not None]
                    highs = [h for h in quotes.get("high", []) if h is not None]
                    lows = [l for l in quotes.get("low", []) if l is not None]
                    if opens:
                        today_open = opens[-1]
                    if highs:
                        day_high = max(h for h in highs)
                    if lows:
                        day_low = min(l for l in lows)
                except Exception:
                    pass

                daily_change = round(price - prev_close, 2)
                daily_change_pct = round((daily_change / prev_close) * 100, 2) if prev_close else 0

                return {
                    "symbol": "XAUUSD",
                    "name": "Gold",
                    "current_price": round(float(price), 2),
                    "open_price": round(float(today_open), 2),
                    "high_price": round(float(day_high), 2),
                    "low_price": round(float(day_low), 2),
                    "previous_close": round(float(prev_close), 2),
                    "daily_change": daily_change,
                    "daily_change_percent": daily_change_pct,
                    "daily_change_pips": format_pips(daily_change),
                    "daily_change_from_open": round(price - today_open, 2),
                    "daily_change_from_open_pct": round(((price - today_open) / today_open) * 100, 2) if today_open else 0,
                    "daily_change_from_open_pips": format_pips(price - today_open),
                    "updated_at": data.get("updatedAt", datetime.utcnow().isoformat()),
                    "fetched_at": datetime.utcnow().isoformat(),
                }
            except MarketDataError:
                raise
            except Exception as e:
                logger.error(f"fetch_gold_price failed: {e}")
                raise MarketDataError(f"Failed to fetch gold price: {e}")

    async def fetch_us100_data(self) -> Dict:
        async with _client() as client:
            try:
                resp = await client.get(
                    "https://query1.finance.yahoo.com/v8/finance/chart/%5ENDX",
                    params={"interval": "1d", "range": "5d"},
                )
                resp.raise_for_status()
                data = resp.json()
                result = data["chart"]["result"][0]
                meta = result["meta"]
                quotes = result["indicators"]["quote"][0]

                current = meta.get("regularMarketPrice", 0)
                prev = meta.get("chartPreviousClose", 0)
                if not current:
                    raise MarketDataError("Yahoo Finance returned no US100 price")

                closes = [c for c in quotes.get("close", []) if c is not None]
                opens = [o for o in quotes.get("open", []) if o is not None]
                highs = [h for h in quotes.get("high", []) if h is not None]
                lows = [l for l in quotes.get("low", []) if l is not None]
                volumes = [v for v in quotes.get("volume", []) if v is not None]

                daily_change = round(current - prev, 2)
                daily_change_pct = round(((current - prev) / prev) * 100, 2) if prev else 0
                weekly_change = round(closes[-1] - closes[0], 2) if len(closes) >= 2 else 0
                weekly_change_pct = round((weekly_change / closes[0]) * 100, 2) if len(closes) >= 2 and closes[0] else 0

                day_high = max(h for h in highs) if highs else current
                day_low = min(l for l in lows) if lows else current

                return {
                    "symbol": "US100",
                    "name": "NASDAQ 100",
                    "current_price": round(current, 2),
                    "open_price": round(opens[-1], 2) if opens else 0,
                    "high_price": round(day_high, 2),
                    "low_price": round(day_low, 2),
                    "previous_close": round(prev, 2),
                    "daily_change": daily_change,
                    "daily_change_percent": daily_change_pct,
                    "daily_change_pips": round(daily_change, 1),
                    "weekly_change": weekly_change,
                    "weekly_change_percent": weekly_change_pct,
                    "weekly_change_pips": round(weekly_change, 1),
                    "volume": sum(volumes),
                    "avg_volume": round(sum(volumes) / max(len(volumes), 1)),
                    "market_state": meta.get("marketState", "UNKNOWN"),
                    "fifty_two_week_high": meta.get("fiftyTwoWeekHigh"),
                    "fifty_two_week_low": meta.get("fiftyTwoWeekLow"),
                    "fetched_at": datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat(),
                }
            except MarketDataError:
                raise
            except Exception as e:
                logger.error(f"fetch_us100_data failed: {e}")
                raise MarketDataError(f"Failed to fetch US100 data: {e}")

    async def fetch_sp500_data(self) -> Dict:
        async with _client() as client:
            try:
                resp = await client.get(
                    "https://query1.finance.yahoo.com/v8/finance/chart/%5EGSPC",
                    params={"interval": "1d", "range": "5d"},
                )
                resp.raise_for_status()
                data = resp.json()
                meta = data["chart"]["result"][0]["meta"]
                current = meta.get("regularMarketPrice", 0)
                prev = meta.get("chartPreviousClose", 0)
                if not current:
                    raise MarketDataError("Yahoo Finance returned no S&P500 price")
                return {
                    "symbol": "SPX",
                    "name": "S&P 500",
                    "current_price": round(current, 2),
                    "previous_close": round(prev, 2),
                    "daily_change": round(current - prev, 2),
                    "daily_change_percent": round(((current - prev) / prev) * 100, 2) if prev else 0,
                    "daily_change_pips": round(current - prev, 1),
                    "market_state": meta.get("marketState", "UNKNOWN"),
                    "fetched_at": datetime.utcnow().isoformat(),
                    "updated_at": datetime.utcnow().isoformat(),
                }
            except MarketDataError:
                raise
            except Exception as e:
                logger.error(f"fetch_sp500_data failed: {e}")
                raise MarketDataError(f"Failed to fetch S&P500 data: {e}")

    async def fetch_usd_strength(self) -> Dict:
        async with _client() as client:
            try:
                resp = await client.get("https://open.er-api.com/v6/latest/USD")
                resp.raise_for_status()
                data = resp.json()
                rates = data.get("rates", {})
                if not rates:
                    raise MarketDataError("Exchange rate API returned no data")

                eurusd = round(1 / rates["EUR"], 5) if rates.get("EUR") else None
                usdjpy = round(rates["JPY"], 3) if rates.get("JPY") else None
                gbpusd = round(1 / rates["GBP"], 5) if rates.get("GBP") else None
                usdchf = round(rates["CHF"], 5) if rates.get("CHF") else None
                usdcad = round(rates["CAD"], 5) if rates.get("CAD") else None
                audusd = round(1 / rates["AUD"], 5) if rates.get("AUD") else None

                return {
                    "symbol": "DXY",
                    "name": "US Dollar Index",
                    "eurusd": eurusd,
                    "usdjpy": usdjpy,
                    "gbpusd": gbpusd,
                    "usdchf": usdchf,
                    "usdcad": usdcad,
                    "audusd": audusd,
                    "updated_at": data.get("time_last_update_utc", datetime.utcnow().isoformat()),
                    "fetched_at": datetime.utcnow().isoformat(),
                }
            except MarketDataError:
                raise
            except Exception as e:
                logger.error(f"fetch_usd_strength failed: {e}")
                raise MarketDataError(f"Failed to fetch USD strength: {e}")

    async def fetch_gold_history(self, interval: str = "1d") -> List[Dict]:
        params = INTERVAL_MAP.get(interval, INTERVAL_MAP["1d"])
        async with _client() as client:
            try:
                resp = await client.get(
                    "https://query1.finance.yahoo.com/v8/finance/chart/XAUUSD=X",
                    params={"interval": params["interval"], "range": params["range"]},
                )
                resp.raise_for_status()
                data = resp.json()
                result = data["chart"]["result"][0]
                timestamps = result.get("timestamp", [])
                quotes = result["indicators"]["quote"][0]
                candles = []
                opens = quotes.get("open", [])
                highs_q = quotes.get("high", [])
                lows_q = quotes.get("low", [])
                closes_q = quotes.get("close", [])
                volumes_q = quotes.get("volume", [])
                for i, ts in enumerate(timestamps):
                    o = opens[i] if i < len(opens) else None
                    h = highs_q[i] if i < len(highs_q) else None
                    l = lows_q[i] if i < len(lows_q) else None
                    c = closes_q[i] if i < len(closes_q) else None
                    v = volumes_q[i] if i < len(volumes_q) else 0
                    if o is not None and h is not None and l is not None and c is not None:
                        candles.append({
                            "time": datetime.utcfromtimestamp(ts).strftime("%Y-%m-%d %H:%M"),
                            "open": round(o, 2),
                            "high": round(h, 2),
                            "low": round(l, 2),
                            "close": round(c, 2),
                            "volume": v or 0,
                            "change": round(c - o, 2),
                            "change_pct": round(((c - o) / o) * 100, 2),
                            "pips": format_pips(c - o),
                        })
                return candles
            except Exception as e:
                logger.error(f"fetch_gold_history failed: {e}")
                raise MarketDataError(f"Failed to fetch gold history: {e}")

    async def fetch_us100_history(self, interval: str = "1d") -> List[Dict]:
        params = INTERVAL_MAP.get(interval, INTERVAL_MAP["1d"])
        async with _client() as client:
            try:
                resp = await client.get(
                    "https://query1.finance.yahoo.com/v8/finance/chart/%5ENDX",
                    params={"interval": params["interval"], "range": params["range"]},
                )
                resp.raise_for_status()
                data = resp.json()
                result = data["chart"]["result"][0]
                timestamps = result.get("timestamp", [])
                quotes = result["indicators"]["quote"][0]
                candles = []
                opens = quotes.get("open", [])
                highs_q = quotes.get("high", [])
                lows_q = quotes.get("low", [])
                closes_q = quotes.get("close", [])
                volumes_q = quotes.get("volume", [])
                for i, ts in enumerate(timestamps):
                    o = opens[i] if i < len(opens) else None
                    h = highs_q[i] if i < len(highs_q) else None
                    l = lows_q[i] if i < len(lows_q) else None
                    c = closes_q[i] if i < len(closes_q) else None
                    v = volumes_q[i] if i < len(volumes_q) else 0
                    if o is not None and h is not None and l is not None and c is not None:
                        candles.append({
                            "time": datetime.utcfromtimestamp(ts).strftime("%Y-%m-%d %H:%M"),
                            "open": round(o, 2),
                            "high": round(h, 2),
                            "low": round(l, 2),
                            "close": round(c, 2),
                            "volume": v or 0,
                            "change": round(c - o, 2),
                            "change_pct": round(((c - o) / o) * 100, 2),
                            "pips": round(c - o, 1),
                        })
                return candles
            except Exception as e:
                logger.error(f"fetch_us100_history failed: {e}")
                raise MarketDataError(f"Failed to fetch US100 history: {e}")

    async def fetch_market_overview(self) -> Dict:
        results = await asyncio.gather(
            self.fetch_gold_price(),
            self.fetch_us100_data(),
            self.fetch_usd_strength(),
            return_exceptions=True,
        )
        gold = results[0] if isinstance(results[0], dict) else {}
        us100 = results[1] if isinstance(results[1], dict) else {}
        usd = results[2] if isinstance(results[2], dict) else {}
        if isinstance(results[0], Exception):
            logger.warning(f"Gold data failed: {results[0]}")
        if isinstance(results[1], Exception):
            logger.warning(f"US100 data failed: {results[1]}")
        if isinstance(results[2], Exception):
            logger.warning(f"USD data failed: {results[2]}")
        return {"gold": gold, "us100": us100, "usd": usd}


market_data_service = MarketDataService()
