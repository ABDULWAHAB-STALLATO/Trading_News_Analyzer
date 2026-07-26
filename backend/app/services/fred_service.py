import httpx
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

FRED_BASE = "https://api.stlouisfed.org/fred/series/observations"
FRED_SERIES = {
    "FEDFUNDS": {"name": "Federal Funds Rate", "category": "Interest Rate", "gold_impact": "negative"},
    "DFF": {"name": "Daily Fed Funds Rate", "category": "Interest Rate", "gold_impact": "negative"},
    "CPIAUCSL": {"name": "CPI (All Urban Consumers)", "category": "Inflation", "gold_impact": "positive"},
    "CPILFESL": {"name": "Core CPI", "category": "Inflation", "gold_impact": "positive"},
    "UNRATE": {"name": "Unemployment Rate", "category": "Employment", "gold_impact": "positive"},
    "PAYEMS": {"name": "Non-Farm Payrolls", "category": "Employment", "gold_impact": "negative"},
    "GDP": {"name": "GDP", "category": "Growth", "gold_impact": "negative"},
    "INDPRO": {"name": "Industrial Production", "category": "Growth", "gold_impact": "neutral"},
    "UMCSENT": {"name": "Michigan Consumer Sentiment", "category": "Consumer", "gold_impact": "neutral"},
    "T10Y2Y": {"name": "10Y-2Y Treasury Spread", "category": "Bonds", "gold_impact": "neutral"},
    "DGS10": {"name": "10-Year Treasury Yield", "category": "Bonds", "gold_impact": "negative"},
    "DGS2": {"name": "2-Year Treasury Yield", "category": "Bonds", "gold_impact": "negative"},
    "DXY": {"name": "Trade Weighted US Dollar Index", "category": "USD", "gold_impact": "negative"},
}

_TIMEOUT = httpx.Timeout(15.0, connect=8.0)


class FredService:
    def __init__(self):
        self._key = settings.FRED_API_KEY
        self._available = bool(self._key)
        self._cache: Dict[str, Dict] = {}
        self._cache_ts: Dict[str, float] = {}
        self._cache_ttl = 3600

    @property
    def is_available(self) -> bool:
        return self._available

    async def get_series(self, series_id: str) -> Optional[Dict]:
        if not self._available:
            return None
        now = datetime.utcnow().timestamp()
        if series_id in self._cache and now - self._cache_ts.get(series_id, 0) < self._cache_ttl:
            return self._cache[series_id]

        try:
            end_date = datetime.utcnow().strftime("%Y-%m-%d")
            start_date = (datetime.utcnow() - timedelta(days=365)).strftime("%Y-%m-%d")
            async with httpx.AsyncClient(timeout=_TIMEOUT) as client:
                resp = await client.get(FRED_BASE, params={
                    "series_id": series_id,
                    "api_key": self._key,
                    "file_type": "json",
                    "observation_start": start_date,
                    "observation_end": end_date,
                    "sort_order": "desc",
                    "limit": 12,
                })
                resp.raise_for_status()
                data = resp.json()
                observations = data.get("observations", [])
                meta = FRED_SERIES.get(series_id, {})

                latest = None
                prev = None
                for obs in observations:
                    if obs.get("value") and obs["value"] != ".":
                        val = float(obs["value"])
                        if latest is None:
                            latest = {"value": val, "date": obs["date"]}
                        elif prev is None:
                            prev = {"value": val, "date": obs["date"]}
                            break

                if latest:
                    change = round(latest["value"] - prev["value"], 4) if prev else 0
                    result = {
                        "series_id": series_id,
                        "name": meta.get("name", series_id),
                        "category": meta.get("category", ""),
                        "gold_impact": meta.get("gold_impact", "neutral"),
                        "latest_value": latest["value"],
                        "latest_date": latest["date"],
                        "previous_value": prev["value"] if prev else None,
                        "previous_date": prev["date"] if prev else None,
                        "change": change,
                        "observations": [{"date": o["date"], "value": float(o["value"]) if o.get("value") and o["value"] != "." else None} for o in observations[:12]],
                        "source": "FRED",
                    }
                    self._cache[series_id] = result
                    self._cache_ts[series_id] = now
                    return result
        except Exception as e:
            logger.warning(f"FRED API error ({series_id}): {e}")
        return None

    async def get_all_indicators(self) -> Dict[str, Dict]:
        tasks = {sid: self.get_series(sid) for sid in FRED_SERIES}
        results = await asyncio.gather(*tasks.values(), return_exceptions=True)
        indicators = {}
        for sid, result in zip(tasks.keys(), results):
            if isinstance(result, dict):
                indicators[sid] = result
        return indicators

    async def get_macro_summary(self) -> Dict:
        indicators = await self.get_all_indicators()

        fed = indicators.get("FEDFUNDS") or indicators.get("DFF")
        cpi = indicators.get("CPIAUCSL")
        core_cpi = indicators.get("CPILFESL")
        unemployment = indicators.get("UNRATE")
        gdp = indicators.get("GDP")
        t10y = indicators.get("DGS10")
        t10y2y = indicators.get("T10Y2Y")
        sentiment = indicators.get("UMCSENT")

        summary = {
            "generated_at": datetime.utcnow().isoformat(),
            "available": True,
            "interest_rates": {
                "fed_funds_rate": fed["latest_value"] if fed else None,
                "fed_trend": fed.get("change", 0) if fed else 0,
                "interpretation": self._interpret_fed(fed) if fed else "Data unavailable",
            },
            "inflation": {
                "cpi": cpi["latest_value"] if cpi else None,
                "core_cpi": core_cpi["latest_value"] if core_cpi else None,
                "trend": cpi.get("change", 0) if cpi else 0,
                "interpretation": self._interpret_inflation(cpi) if cpi else "Data unavailable",
            },
            "employment": {
                "unemployment_rate": unemployment["latest_value"] if unemployment else None,
                "trend": unemployment.get("change", 0) if unemployment else 0,
                "interpretation": self._interpret_employment(unemployment) if unemployment else "Data unavailable",
            },
            "growth": {
                "gdp": gdp["latest_value"] if gdp else None,
                "interpretation": f"Latest GDP: {gdp['latest_value']}B" if gdp else "Data unavailable",
            },
            "bonds": {
                "treasury_10y": t10y["latest_value"] if t10y else None,
                "yield_curve_spread": t10y2y["latest_value"] if t10y2y else None,
                "curve_status": self._interpret_yield_curve(t10y2y) if t10y2y else "Data unavailable",
            },
            "consumer": {
                "sentiment": sentiment["latest_value"] if sentiment else None,
                "interpretation": self._interpret_sentiment(sentiment) if sentiment else "Data unavailable",
            },
            "indicators": indicators,
        }
        return summary

    def _interpret_fed(self, data: Optional[Dict]) -> str:
        if not data:
            return "Data unavailable"
        rate = data["latest_value"]
        change = data.get("change", 0)
        if change > 0:
            return f"Fed hiking: rate at {rate}%. Hawkish stance. Bearish for gold."
        elif change < 0:
            return f"Fed cutting: rate at {rate}%. Dovish stance. Bullish for gold."
        return f"Fed on hold at {rate}%. Watch for forward guidance."

    def _interpret_inflation(self, data: Optional[Dict]) -> str:
        if not data:
            return "Data unavailable"
        cpi = data["latest_value"]
        change = data.get("change", 0)
        if change > 0:
            return f"Inflation rising (CPI: {cpi}). May delay rate cuts. Mixed for gold."
        elif change < 0:
            return f"Inflation cooling (CPI: {cpi}). Opens door for rate cuts. Bullish for gold."
        return f"Inflation stable (CPI: {cpi})."

    def _interpret_employment(self, data: Optional[Dict]) -> str:
        if not data:
            return "Data unavailable"
        rate = data["latest_value"]
        change = data.get("change", 0)
        if change > 0:
            return f"Unemployment rising to {rate}%. Weakening labor market. Bullish for gold."
        elif change < 0:
            return f"Unemployment falling to {rate}%. Strong labor market. Hawkish Fed."
        return f"Unemployment at {rate}%."

    def _interpret_yield_curve(self, data: Optional[Dict]) -> str:
        if not data:
            return "Data unavailable"
        spread = data["latest_value"]
        if spread < 0:
            return f"INVERTED curve ({spread}%). Recession signal. Very bullish for gold."
        elif spread < 0.5:
            return f"Flat curve ({spread}%). Economic uncertainty. Mildly bullish gold."
        return f"Normal curve ({spread}%). Healthy economy."

    def _interpret_sentiment(self, data: Optional[Dict]) -> str:
        if not data:
            return "Data unavailable"
        val = data["latest_value"]
        if val < 60:
            return f"Consumer pessimism ({val}). Risk-off sentiment. Bullish for gold."
        elif val > 80:
            return f"Consumer optimism ({val}). Risk-on sentiment. Bearish for gold."
        return f"Consumer neutral ({val})."


fred_service = FredService()
