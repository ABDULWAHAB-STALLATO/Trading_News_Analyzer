import re
import logging
from datetime import datetime, timedelta
from typing import Dict, List
from app.services.keywords import (
    TIER1_SOURCES, TRUMP_KEYWORDS, GEO_KEYWORDS, AI_KEYWORDS, CATEGORY_MAP,
    word_match,
)

logger = logging.getLogger(__name__)


def _safe_str(text) -> str:
    if isinstance(text, str):
        return text.lower()
    return ""


def _count_matches(text: str, keywords: list) -> int:
    return sum(1 for kw in keywords if re.search(r'\b' + re.escape(kw) + r'\b', text))


def _merge_themes(articles: List[Dict], max_themes: int = 3) -> List[Dict]:
    themes = {}
    for a in articles:
        text = f"{_safe_str(a.get('title', ''))} {_safe_str(a.get('summary', ''))}"

        if word_match(text, ["trump", "tariff", "trade war", "trade policy"]):
            theme_key = "trump_trade"
        elif word_match(text, ["fed", "fomc", "powell", "interest rate"]):
            theme_key = "fed_policy"
        elif word_match(text, ["war", "conflict", "israel", "iran", "russia", "ukraine", "sanctions"]):
            theme_key = "geopolitics"
        elif word_match(text, ["nvidia", "ai", "chip", "semiconductor", "openai", "google ai"]):
            theme_key = "ai_tech"
        elif word_match(text, ["cpi", "inflation", "pce", "ppi"]):
            theme_key = "inflation"
        elif word_match(text, ["nfp", "payroll", "unemployment", "employment"]):
            theme_key = "employment"
        elif word_match(text, ["gdp", "growth", "recession"]):
            theme_key = "growth"
        elif word_match(text, ["treasury", "yield", "bond", "10y"]):
            theme_key = "treasuries"
        elif word_match(text, ["dollar", "dxy", "usd", "forex"]):
            theme_key = "usd"
        elif word_match(text, ["china", "trade", "tariff"]):
            theme_key = "china_trade"
        else:
            theme_key = "other"

        if theme_key not in themes:
            imp = a.get("impact_level", "low")
            themes[theme_key] = {
                "theme": theme_key,
                "articles": [],
                "importance": imp,
                "source_tier1_count": 0,
                "gold_impacts": {"positive": 0, "negative": 0, "neutral": 0},
                "us100_impacts": {"positive": 0, "negative": 0, "neutral": 0},
            }

        t = themes[theme_key]
        t["articles"].append(a)
        if a.get("source") in TIER1_SOURCES:
            t["source_tier1_count"] += 1
        gi = a.get("gold_impact", "neutral")
        ui = a.get("us100_impact", "neutral")
        t["gold_impacts"][gi] = t["gold_impacts"].get(gi, 0) + 1
        t["us100_impacts"][ui] = t["us100_impacts"].get(ui, 0) + 1

    sorted_themes = sorted(themes.values(), key=lambda x: (
        x["importance"] == "high",
        x["source_tier1_count"],
        len(x["articles"]),
    ), reverse=True)

    return sorted_themes[:max_themes]


def _determine_narrative(theme_data: List[Dict], asset: str) -> str:
    if not theme_data:
        return "No dominant narrative detected."

    dominant = theme_data[0]
    theme_name = dominant["theme"].replace("_", " ").title()
    count = len(dominant["articles"])
    tier1 = dominant["source_tier1_count"]

    impacts = dominant.get(f"{asset}_impacts", {})
    bull = impacts.get("positive", 0)
    bear = impacts.get("negative", 0)

    if bull > bear:
        direction = "supportive"
    elif bear > bull:
        direction = "pressuring"
    else:
        direction = "mixed"

    confidence = min(70, 10 + tier1 * 8 + count * 3 + (5 if count > 5 else 0))

    return f"{theme_name} is {direction} for {asset.upper()} ({count} articles, {tier1} Tier 1 sources, {confidence}% confidence)."


class MarketContextEngine:
    def build_market_context(self, all_analyses: Dict) -> Dict:
        now = datetime.utcnow()

        news_intel = all_analyses.get("news_intelligence", {})
        economic = all_analyses.get("economic_analysis", {})
        calendar = all_analyses.get("calendar", [])
        gold_analysis = all_analyses.get("gold_analysis", {})
        us100_analysis = all_analyses.get("us100_analysis", {})
        sentiment = all_analyses.get("sentiment", {})
        trump = all_analyses.get("trump", [])
        geo = all_analyses.get("geopolitical", [])
        ai_headlines = all_analyses.get("ai_headlines", [])
        prices = all_analyses.get("prices", {})
        drivers = all_analyses.get("drivers", {})

        all_articles = self._collect_articles(all_analyses)

        gold_news = [a for a in all_articles if a.get("affects_gold") or a.get("gold_impact") in ["positive", "negative"]]
        us100_news = [a for a in all_articles if a.get("affects_us100") or a.get("us100_impact") in ["positive", "negative"]]

        gold_themes = _merge_themes(gold_news, 3)
        us100_themes = _merge_themes(us100_news, 3)

        gold_sentiment = sentiment.get("gold", {})
        us100_sentiment = sentiment.get("us100", {})

        gold_price = prices.get("gold", {})
        us100_price = prices.get("us100", {})

        gold_direction = gold_analysis.get("direction", "neutral")
        us100_direction = us100_analysis.get("direction", "neutral")

        risk_regime = self._determine_risk_regime(geo, prices, all_articles)
        gold_bullish = len([a for a in gold_news if a.get("gold_impact") == "positive"])
        gold_bearish = len([a for a in gold_news if a.get("gold_impact") == "negative"])
        us100_bullish = len([a for a in us100_news if a.get("us100_impact") == "positive"])
        us100_bearish = len([a for a in us100_news if a.get("us100_impact") == "negative"])

        context = {
            "generated_at": now.isoformat(),
            "macro_narrative": self._build_macro_narrative(economic, sentiment, prices),
            "market_sentiment": {
                "overall": sentiment.get("overall", {}).get("bias", "neutral"),
                "gold_bias": gold_sentiment.get("bias", gold_direction),
                "us100_bias": us100_sentiment.get("bias", us100_direction),
                "risk_regime": risk_regime,
                "net_score": sentiment.get("overall", {}).get("weighted_sentiment", 0),
            },
            "risk_regime": risk_regime,
            "gold_outlook": self._build_asset_outlook(
                gold_direction, gold_price, gold_bullish, gold_bearish,
                gold_themes, gold_news, "gold", gold_analysis.get("confidence_score", 50)
            ),
            "us100_outlook": self._build_asset_outlook(
                us100_direction, us100_price, us100_bullish, us100_bearish,
                us100_themes, us100_news, "us100", us100_analysis.get("confidence_score", 50)
            ),
            "usd_outlook": self._build_usd_outlook(prices, all_articles),
            "fed_outlook": self._build_fed_outlook(economic),
            "treasuries_narrative": self._build_treasuries_narrative(all_articles),
            "dxy_narrative": self._build_dxy_narrative(prices),
            "inflation_outlook": self._build_inflation_outlook(economic),
            "employment_outlook": self._build_employment_outlook(economic),
            "growth_outlook": self._build_growth_outlook(economic),
            "trump_narrative": self._build_trump_narrative(trump),
            "geopolitical_narrative": self._build_geo_narrative(geo),
            "ai_narrative": self._build_ai_narrative(ai_headlines),
            "active_drivers": {"gold": gold_themes, "us100": us100_themes},
            "confidence": {
                "gold": gold_analysis.get("confidence_score", 50),
                "us100": us100_analysis.get("confidence_score", 50),
                "overall": round((gold_analysis.get("confidence_score", 50) + us100_analysis.get("confidence_score", 50)) / 2, 1),
            },
            "last_updated": now.isoformat(),
        }
        return context

    def _collect_articles(self, all_analyses: Dict) -> List[Dict]:
        seen_urls = set()
        all_articles = []

        def add_unique(items):
            for item in items:
                if not isinstance(item, dict):
                    continue
                url = item.get("url", "")
                title = item.get("title", "")
                key = url or title
                if key and key in seen_urls:
                    continue
                if key:
                    seen_urls.add(key)
                all_articles.append(item)

        news_intel = all_analyses.get("news_intelligence", {})
        for key in ["tier1", "tier2"]:
            add_unique(news_intel.get(key, []))

        trump = all_analyses.get("trump", [])
        geo = all_analyses.get("geopolitical", [])
        ai_headlines = all_analyses.get("ai_headlines", [])

        add_unique(trump if isinstance(trump, list) else [])
        add_unique(geo if isinstance(geo, list) else [])
        add_unique(ai_headlines if isinstance(ai_headlines, list) else [])
        return all_articles

    def _determine_risk_regime(self, geo, prices, all_articles) -> str:
        geo_high = len([a for a in (geo if isinstance(geo, list) else []) if a.get("impact_level") == "high"])

        gold_price = prices.get("gold", {})
        us100_price = prices.get("us100", {})
        gold_chg = gold_price.get("daily_change", 0) or 0
        us100_chg = us100_price.get("daily_change", 0) or 0

        risk_score = 0
        if geo_high >= 3:
            risk_score += 3
        elif geo_high >= 1:
            risk_score += 1

        if gold_chg > 0 and us100_chg < 0:
            risk_score += 1
        elif gold_chg < 0 and us100_chg > 0:
            risk_score -= 1

        geo_gold_positive = len([a for a in (geo if isinstance(geo, list) else []) if a.get("gold_impact") == "positive"])
        if geo_gold_positive > 3:
            risk_score += 2

        if risk_score >= 3:
            return "risk-off"
        elif risk_score >= 1:
            return "cautious"
        return "risk-on"

    def _build_asset_outlook(self, direction, price_data, bullish, bearish, themes, news, asset, confidence) -> Dict:
        return {
            "direction": direction,
            "confidence": confidence,
            "price": price_data.get("current_price", 0),
            "daily_change": price_data.get("daily_change", 0),
            "bullish_factors": bullish,
            "bearish_factors": bearish,
            "top_drivers": themes,
            "narrative": _determine_narrative(themes, asset),
            "supporting": [a.get("title", "") for a in news if a.get(f"{asset}_impact") == "positive"][:3],
            "opposing": [a.get("title", "") for a in news if a.get(f"{asset}_impact") == "negative"][:3],
            "risk_factors": [a.get("title", "") for a in news if a.get("impact_level") == "high"][:2],
        }

    def _build_usd_outlook(self, prices, all_articles) -> Dict:
        usd = prices.get("usd", {})
        eurusd = usd.get("eurusd", 0)

        usd_articles = [a for a in all_articles if word_match(_safe_str(a.get("title", "") + " " + (a.get("summary") or "")), ["dollar", "dxy", "usd"])]
        usd_bull = len([a for a in usd_articles if a.get("gold_impact") == "negative"])
        usd_bear = len([a for a in usd_articles if a.get("gold_impact") == "positive"])

        if usd_bull > usd_bear:
            usd_bias = "bullish"
        elif usd_bear > usd_bull:
            usd_bias = "bearish"
        else:
            usd_bias = "neutral"

        if eurusd > 1.10:
            narrative = f"Dollar weakened (EUR/USD {eurusd:.4f}). Supports gold, pressures exporters."
        elif eurusd < 1.05:
            narrative = f"Dollar strengthened (EUR/USD {eurusd:.4f}). Headwind for gold, tailwind for USD-denominated assets."
        else:
            narrative = f"Dollar mixed (EUR/USD {eurusd:.4f})."

        return {"bias": usd_bias, "narrative": narrative}

    def _build_macro_narrative(self, economic, sentiment, prices) -> str:
        parts = []
        outlook = economic.get("weekly_outlook", {})
        if outlook.get("dominant_theme"):
            parts.append(f"Dominant theme: {outlook['dominant_theme']}.")
        gold_bias = outlook.get("gold_bias", "neutral")
        us100_bias = outlook.get("us100_bias", "neutral")
        if gold_bias != "neutral":
            parts.append(f"Gold outlook: {gold_bias} ({outlook.get('gold_bullish_factors', 0)} bullish vs {outlook.get('gold_bearish_factors', 0)} bearish factors).")
        if us100_bias != "neutral":
            parts.append(f"US100 outlook: {us100_bias} ({outlook.get('us100_bullish_factors', 0)} bullish vs {outlook.get('us100_bearish_factors', 0)} bearish factors).")
        overall = sentiment.get("overall", {}).get("bias", "neutral")
        if overall != "neutral":
            parts.append(f"Market sentiment: {overall}.")
        return " ".join(parts) if parts else "Mixed signals across asset classes."

    def _build_trump_narrative(self, trump_articles) -> str:
        if not trump_articles:
            return "No significant Trump market impact detected."
        high = [a for a in trump_articles if a.get("impact_level") == "high"]
        if high:
            return f"Trump activity: {len(high)} high-impact headlines. Markets monitoring tariff/trade policy developments."
        return f"Trump coverage: {len(trump_articles)} articles tracked. No immediate market-moving events."

    def _build_geo_narrative(self, geo_articles) -> str:
        if not geo_articles:
            return "No significant geopolitical developments."
        high = [a for a in geo_articles if a.get("impact_level") == "high"]
        if high:
            return f"Geopolitical tension elevated: {len(high)} high-impact events. Safe-haven demand {'elevated' if len(high) > 1 else 'stable'}."
        return f"Geopolitical risk: {len(geo_articles)} developments monitored."

    def _build_ai_narrative(self, ai_articles) -> str:
        if not ai_articles:
            return "No significant AI/tech developments."
        return f"AI sector: {len(ai_articles)} headlines tracked. Technology narrative active."

    def _build_fed_outlook(self, economic) -> str:
        events = economic.get("five_day_outlook", {}).get("upcoming_events", [])
        fed_events = [e for e in events if word_match(_safe_str(e.get("event_name", "")), ["fed", "fomc", "interest rate"])]
        if fed_events:
            return f"Fed: {len(fed_events)} upcoming events. Market pricing rate expectations."
        return "Fed: No imminent policy decisions. Focus on data releases."

    def _build_treasuries_narrative(self, all_articles) -> str:
        treasury_articles = [a for a in all_articles if word_match(_safe_str(a.get("title", "") + " " + (a.get("summary") or "")), ["treasury", "yield", "bond", "10y"])]
        if treasury_articles:
            return f"Treasuries: {len(treasury_articles)} articles. Yield movements key for risk asset pricing."
        return "Treasuries: Stable yields. Monitor for direction changes."

    def _build_dxy_narrative(self, prices) -> str:
        usd = prices.get("usd", {})
        eurusd = usd.get("eurusd", 0)
        if eurusd > 1.10:
            return f"DXY: Dollar weakened (EUR/USD {eurusd:.4f}). Supports gold."
        elif eurusd < 1.05:
            return f"DXY: Dollar strengthened (EUR/USD {eurusd:.4f}). Headwind for gold."
        return f"DXY: Dollar mixed (EUR/USD {eurusd:.4f})."

    def _build_inflation_outlook(self, economic) -> str:
        events = economic.get("five_day_outlook", {}).get("upcoming_events", [])
        inflation_events = [e for e in events if word_match(_safe_str(e.get("event_name", "")), ["cpi", "inflation", "pce", "ppi"])]
        if inflation_events:
            return f"Inflation: {len(inflation_events)} data releases upcoming."
        return "Inflation: No imminent data releases."

    def _build_employment_outlook(self, economic) -> str:
        events = economic.get("five_day_outlook", {}).get("upcoming_events", [])
        emp_events = [e for e in events if word_match(_safe_str(e.get("event_name", "")), ["employment", "payroll", "unemployment", "jobless"])]
        if emp_events:
            return f"Employment: {len(emp_events)} data releases upcoming."
        return "Employment: No imminent labor data releases."

    def _build_growth_outlook(self, economic) -> str:
        events = economic.get("five_day_outlook", {}).get("upcoming_events", [])
        growth_events = [e for e in events if word_match(_safe_str(e.get("event_name", "")), ["gdp", "growth", "ism", "pmi", "retail"])]
        if growth_events:
            return f"Growth: {len(growth_events)} indicators upcoming."
        return "Growth: No imminent growth data releases."


market_context_engine = MarketContextEngine()
