import httpx
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from app.services.keywords import GOLD_IMPACT_CALENDAR, CATEGORY_FROM_TITLE

logger = logging.getLogger(__name__)

FOREX_FACTORY_JSON_URLS = [
    "https://nfs.faireconomy.media/ff_calendar_thisweek.json",
    "https://nfs.faireconomy.media/ff_calendar_nextweek.json",
]

IMPACT_MAP = {
    "High": 3,
    "Medium": 2,
    "Low": 1,
    "Holiday": 0,
}

COUNTRY_MAP = {
    "USD": "US", "EUR": "EU", "GBP": "GB", "JPY": "JP",
    "AUD": "AU", "CAD": "CA", "CHF": "CH", "NZD": "NZ", "CNY": "CN",
}

_TIMEOUT = httpx.Timeout(15.0, connect=8.0)
_HEADERS = {"User-Agent": "Mozilla/5.0"}


class CalendarService:
    def __init__(self):
        self._cache: List[Dict] = []
        self._last_fetch: Optional[datetime] = None
        self._cache_ttl = timedelta(minutes=10)

    async def fetch_forex_factory_calendar(self) -> List[Dict]:
        now = datetime.utcnow()
        if self._cache and self._last_fetch and (now - self._last_fetch) < self._cache_ttl:
            return self._cache

        all_events = []
        async with httpx.AsyncClient(timeout=_TIMEOUT, headers=_HEADERS, verify=False) as client:
            for url in FOREX_FACTORY_JSON_URLS:
                try:
                    resp = await client.get(url)
                    resp.raise_for_status()
                    events = self._parse_json_events(resp.json())
                    all_events.extend(events)
                except Exception as e:
                    logger.warning(f"ForexFactory JSON fetch failed for {url}: {e}")

        if all_events:
            seen = set()
            unique = []
            for evt in all_events:
                key = f"{evt['event_name']}_{evt['date']}"
                if key not in seen:
                    seen.add(key)
                    unique.append(evt)
            unique.sort(key=lambda x: x["date"])
            self._cache = unique
            self._last_fetch = now
            logger.info(f"Fetched {len(unique)} calendar events from ForexFactory JSON")
            return unique

        return self._cache if self._cache else self._fallback_events()

    def _parse_json_events(self, data: list) -> List[Dict]:
        events = []
        for item in data:
            country = item.get("country", "")
            if country != "USD":
                continue
            title = item.get("title", "")
            if not title:
                continue
            impact_str = item.get("impact", "Low")
            impact = IMPACT_MAP.get(impact_str, 1)
            cat = self._infer_category(title)
            date_str = item.get("date", "")
            forecast = item.get("forecast", "")
            previous = item.get("previous", "")

            try:
                dt = datetime.fromisoformat(date_str)
                date_iso = dt.isoformat()
                time_str = dt.strftime("%H:%M")
            except (ValueError, TypeError):
                date_iso = date_str
                time_str = ""

            events.append({
                "event_name": title,
                "country": COUNTRY_MAP.get(country, country),
                "currency": country,
                "date": date_iso,
                "time_str": time_str,
                "importance": impact,
                "category": cat,
                "forecast": forecast if forecast else None,
                "previous": previous if previous else None,
                "actual": None,
                "expected_impact_on_gold": GOLD_IMPACT_CALENDAR.get(cat, "neutral"),
                "impact_description": f"{title} - {COUNTRY_MAP.get(country, country)} ({country})",
                "source": "ForexFactory",
                "stale": False,
            })
        return events

    def _infer_category(self, title: str) -> str:
        tl = title.lower()
        for kw, cat in CATEGORY_FROM_TITLE.items():
            if kw in tl:
                return cat
        return "General"

    def _fallback_events(self) -> List[Dict]:
        now = datetime.utcnow()
        today = now.replace(hour=0, minute=0, second=0, microsecond=0)
        events_data = [
            (1, 8, 30, 3, "CPI (MoM)", "Inflation", "positive"),
            (1, 8, 30, 3, "CPI (YoY)", "Inflation", "positive"),
            (1, 8, 30, 3, "Core CPI (MoM)", "Inflation", "positive"),
            (1, 10, 0, 2, "PPI (MoM)", "Inflation", "positive"),
            (2, 8, 30, 3, "Non-Farm Payrolls", "Employment", "negative"),
            (2, 8, 30, 3, "Unemployment Rate", "Employment", "negative"),
            (2, 10, 0, 2, "Average Hourly Earnings (MoM)", "Employment", "negative"),
            (3, 8, 30, 3, "GDP (QoQ)", "GDP", "negative"),
            (3, 10, 0, 3, "ISM Manufacturing PMI", "PMI", "neutral"),
            (3, 10, 0, 2, "ISM Services PMI", "PMI", "neutral"),
            (4, 14, 0, 3, "Fed Interest Rate Decision", "Interest Rate", "negative"),
            (4, 14, 30, 3, "FOMC Statement", "Interest Rate", "negative"),
            (5, 14, 0, 3, "FOMC Minutes", "Interest Rate", "negative"),
            (2, 8, 30, 2, "Retail Sales (MoM)", "Consumer", "neutral"),
            (3, 10, 0, 2, "Consumer Confidence", "Consumer", "neutral"),
            (5, 10, 0, 2, "Michigan Consumer Sentiment", "Consumer", "neutral"),
            (1, 8, 30, 2, "Initial Jobless Claims", "Employment", "negative"),
            (4, 8, 30, 1, "Housing Starts", "Housing", "neutral"),
            (4, 8, 30, 1, "Building Permits", "Housing", "neutral"),
            (1, 10, 30, 1, "Crude Oil Inventories", "Energy", "neutral"),
        ]
        events = []
        for (day_offset, hour, minute, imp, name, cat, gold_impact) in events_data:
            event_date = today + timedelta(days=(day_offset % 7), hours=hour, minutes=minute)
            if event_date < now:
                event_date += timedelta(days=7)
            events.append({
                "event_name": name,
                "country": "US",
                "currency": "USD",
                "date": event_date.isoformat(),
                "time_str": event_date.strftime("%H:%M"),
                "importance": imp,
                "category": cat,
                "forecast": None,
                "previous": None,
                "actual": None,
                "expected_impact_on_gold": gold_impact,
                "impact_description": f"{name} - US (USD)",
                "source": "ForexFactory (fallback - data may be outdated)",
                "stale": True,
            })
        events.sort(key=lambda x: x["date"])
        return events

    async def generate_upcoming_events(self, days_ahead: int = 30) -> List[Dict]:
        events = await self.fetch_forex_factory_calendar()
        if not events:
            logger.warning("No events from ForexFactory, using fallback")
            events = self._fallback_events()
        cut_date = datetime.utcnow() + timedelta(days=days_ahead)
        filtered = []
        for e in events:
            try:
                if datetime.fromisoformat(e["date"]) <= cut_date:
                    filtered.append(e)
            except (ValueError, KeyError):
                continue
        filtered.sort(key=lambda x: x["date"])
        return filtered


calendar_service = CalendarService()
