import json
import asyncio
import logging
from datetime import datetime
from fastapi import APIRouter
from app.core.cache import cache_get, cache_set
from app.services.ai_service import ai_service
from app.services.market_data import market_data_service, MarketDataError
from app.services.news_service import news_service
from app.services.calendar_service import calendar_service
from app.services.market_intelligence import market_context_engine
from app.services.keywords import (
    TIER1_SOURCES, TRUMP_KEYWORDS, GEO_KEYWORDS, AI_KEYWORDS, USD_KEYWORDS, word_match,
)
from app.schemas.news import ChatMessage, ChatResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ai", tags=["AI Analysis"])


def _classify_news(article):
    text = f"{article.get('title', '')} {article.get('summary', '')}".lower()
    categories = []
    if word_match(text, ["gold", "xau", "bullion", "precious metal", "safe haven"]): categories.append("gold")
    if word_match(text, ["nasdaq", "tech", "earnings", "apple", "microsoft", "nvidia", "semiconductor", "ai", "stock", "s&p", "growth"]): categories.append("us100")
    if word_match(text, ["dollar", "dxy", "forex", "currency", "rate", "fed", "treasury", "yield"]): categories.append("usd")
    if word_match(text, TRUMP_KEYWORDS): categories.append("trump")
    if word_match(text, GEO_KEYWORDS): categories.append("geopolitics")
    if word_match(text, AI_KEYWORDS): categories.append("ai_tech")
    return categories


@router.get("/gold-analysis")
async def get_gold_analysis():
    try:
        cached = await cache_get("ai:gold_analysis")
        if cached:
            return json.loads(cached)
        news_items = await news_service.fetch_rss_feeds()
        market_data = await market_data_service.fetch_market_overview()
        analysis = await ai_service.generate_gold_analysis(news_items, market_data)
        await cache_set("ai:gold_analysis", json.dumps(analysis, default=str), ttl=300)
        return analysis
    except Exception as e:
        logger.error(f"get_gold_analysis failed: {e}")
        return {"error": str(e), "direction": "neutral", "confidence_score": 0}


@router.get("/us100-analysis")
async def get_us100_analysis():
    try:
        cached = await cache_get("ai:us100_analysis")
        if cached:
            return json.loads(cached)
        news_items = await news_service.fetch_rss_feeds()
        market_data = await market_data_service.fetch_market_overview()
        analysis = await ai_service.generate_us100_analysis(news_items, market_data)
        await cache_set("ai:us100_analysis", json.dumps(analysis, default=str), ttl=300)
        return analysis
    except Exception as e:
        logger.error(f"get_us100_analysis failed: {e}")
        return {"error": str(e), "direction": "neutral", "confidence_score": 0}


@router.get("/asset-drivers")
async def get_asset_drivers():
    try:
        cached = await cache_get("ai:asset_drivers")
        if cached:
            return json.loads(cached)
        news_items = await news_service.fetch_rss_feeds()
        drivers = await ai_service.generate_asset_drivers(news_items)
        await cache_set("ai:asset_drivers", json.dumps(drivers, default=str), ttl=300)
        return drivers
    except Exception as e:
        logger.error(f"get_asset_drivers failed: {e}")
        return {"gold": {}, "us100": {}, "error": str(e)}


@router.get("/sentiment")
async def get_market_sentiment():
    try:
        cached = await cache_get("ai:sentiment")
        if cached:
            return json.loads(cached)
        news_items = await news_service.fetch_rss_feeds()
        sentiment = await ai_service.generate_market_sentiment(news_items)
        await cache_set("ai:sentiment", json.dumps(sentiment, default=str), ttl=300)
        return sentiment
    except Exception as e:
        logger.error(f"get_market_sentiment failed: {e}")
        return {"overall": {"bias": "neutral", "weighted_sentiment": 0}, "gold": {"bias": "neutral"}, "us100": {"bias": "neutral"}}


@router.get("/news-impact")
async def get_news_impact_analysis():
    try:
        cached = await cache_get("ai:news_impact")
        if cached:
            return json.loads(cached)
        articles = await news_service.fetch_rss_feeds()
        impacts = [{**a, "gold_impact": a.get("gold_impact", "neutral"),
                     "gold_impact_score": a.get("gold_impact_score", 0),
                     "us100_impact": a.get("us100_impact", "neutral"),
                     "us100_impact_score": a.get("us100_impact_score", 0),
                     "confidence": a.get("importance", 1) * 25} for a in articles[:30]]
        impacts.sort(key=lambda x: abs(x.get("gold_impact_score", 0)) + abs(x.get("us100_impact_score", 0)), reverse=True)
        await cache_set("ai:news_impact", json.dumps(impacts[:20], default=str), ttl=300)
        return impacts[:20]
    except Exception as e:
        logger.error(f"get_news_impact_analysis failed: {e}")
        return []


@router.get("/calendar")
async def get_economic_calendar():
    try:
        cached = await cache_get("ai:calendar")
        if cached:
            return json.loads(cached)
        events = await calendar_service.generate_upcoming_events(days_ahead=30)
        await cache_set("ai:calendar", json.dumps(events, default=str), ttl=600)
        return events
    except Exception as e:
        logger.error(f"get_economic_calendar failed: {e}")
        return []


@router.get("/trump-tracker")
async def get_trump_tracker():
    try:
        cached = await cache_get("ai:trump_tracker")
        if cached:
            return json.loads(cached)
        articles = await news_service.fetch_rss_feeds()
        trump_articles = [
            a for a in articles
            if word_match(f"{a.get('title', '')} {(a.get('summary') or '')}".lower(), TRUMP_KEYWORDS)
        ]
        trump_articles.sort(key=lambda x: x.get("published_at", ""), reverse=True)
        await cache_set("ai:trump_tracker", json.dumps(trump_articles[:15], default=str), ttl=120)
        return trump_articles[:15]
    except Exception as e:
        logger.error(f"get_trump_tracker failed: {e}")
        return []


@router.get("/geopolitical-risk")
async def get_geopolitical_risk():
    try:
        cached = await cache_get("ai:geopolitical_risk")
        if cached:
            return json.loads(cached)
        articles = await news_service.fetch_rss_feeds()
        geo_articles = [
            a for a in articles
            if word_match(f"{a.get('title', '')} {(a.get('summary') or '')}".lower(), GEO_KEYWORDS)
        ]
        geo_articles.sort(key=lambda x: x.get("published_at", ""), reverse=True)
        await cache_set("ai:geopolitical_risk", json.dumps(geo_articles[:15], default=str), ttl=120)
        return geo_articles[:15]
    except Exception as e:
        logger.error(f"get_geopolitical_risk failed: {e}")
        return []


@router.post("/chat")
async def chat(message: ChatMessage):
    try:
        results = await asyncio.gather(
            market_data_service.fetch_gold_price(),
            market_data_service.fetch_us100_data(),
            return_exceptions=True,
        )
        gold_data = results[0] if isinstance(results[0], dict) else {}
        us100_data = results[1] if isinstance(results[1], dict) else {}
        context = {
            "gold_price": gold_data.get("current_price", 0),
            "gold_change": gold_data.get("daily_change", 0),
            "us100_price": us100_data.get("current_price", 0),
            "us100_change": us100_data.get("daily_change", 0),
        }
        response = await ai_service.chat_with_ai(message.message, context)
        return ChatResponse(response=response, context_used=[])
    except Exception as e:
        logger.error(f"chat failed: {e}")
        return ChatResponse(response="I'm having trouble accessing market data. Please try again.", context_used=[])


@router.get("/alerts/latest")
async def get_latest_alerts():
    try:
        cached = await cache_get("ai:alerts")
        if cached:
            return json.loads(cached)
        articles = await news_service.fetch_rss_feeds()
        alerts = []
        for article in articles:
            if article.get("importance", 0) >= 2:
                severity = "critical" if article.get("importance") == 3 else "warning"
                symbols = []
                if article.get("affects_gold"):
                    symbols.append("XAUUSD")
                if article.get("affects_us100"):
                    symbols.append("US100")
                alerts.append({
                    "alert_type": "breaking_news" if article.get("is_breaking") else "high_impact",
                    "title": article["title"][:200],
                    "message": article.get("summary", "")[:300],
                    "severity": severity,
                    "symbols": symbols,
                    "created_at": article.get("fetched_at", ""),
                })
            if len(alerts) >= 15:
                break
        await cache_set("ai:alerts", json.dumps(alerts, default=str), ttl=60)
        return alerts
    except Exception as e:
        logger.error(f"get_latest_alerts failed: {e}")
        return []


@router.get("/economic-analysis")
async def get_economic_analysis():
    try:
        cached = await cache_get("ai:economic_analysis")
        if cached:
            return json.loads(cached)

        results = await asyncio.gather(
            calendar_service.generate_upcoming_events(days_ahead=30),
            news_service.fetch_rss_feeds(),
            market_data_service.fetch_gold_price(),
            market_data_service.fetch_us100_data(),
            return_exceptions=True,
        )

        events = results[0] if isinstance(results[0], list) else []
        news_items = results[1] if isinstance(results[1], list) else []
        gold_data = results[2] if isinstance(results[2], dict) else {}
        us100_data = results[3] if isinstance(results[3], dict) else {}

        now = datetime.utcnow()

        past_events = []
        upcoming_events = []
        for evt in events:
            try:
                evt_date = datetime.fromisoformat(evt["date"])
            except (ValueError, KeyError):
                continue
            if evt_date <= now:
                past_events.append(evt)
            else:
                upcoming_events.append(evt)

        high_impact_events = [e for e in upcoming_events if e.get("importance", 0) >= 3]
        moderate_impact_events = [e for e in upcoming_events if e.get("importance", 0) == 2]

        gold_news = [n for n in news_items if n.get("affects_gold")]
        us100_news = [n for n in news_items if n.get("affects_us100")]

        gold_bullish_count = len([n for n in gold_news if n.get("gold_impact") == "positive"])
        gold_bearish_count = len([n for n in gold_news if n.get("gold_impact") == "negative"])
        us100_bullish_count = len([n for n in us100_news if n.get("us100_impact") == "positive"])
        us100_bearish_count = len([n for n in us100_news if n.get("us100_impact") == "negative"])

        gold_bias = "bullish" if gold_bullish_count > gold_bearish_count else "bearish" if gold_bearish_count > gold_bullish_count else "neutral"
        us100_bias = "bullish" if us100_bullish_count > us100_bearish_count else "bearish" if us100_bearish_count > us100_bullish_count else "neutral"
        usd_bias = "bearish" if gold_bias == "bullish" else "bullish" if gold_bias == "bearish" else "neutral"

        analysis = {
            "generated_at": now.isoformat(),
            "market_data": {
                "gold": {"price": gold_data.get("current_price"), "change": gold_data.get("daily_change"), "change_pct": gold_data.get("daily_change_percent")},
                "us100": {"price": us100_data.get("current_price"), "change": us100_data.get("daily_change"), "change_pct": us100_data.get("daily_change_percent")},
            },
            "five_day_review": {
                "past_events": past_events,
                "event_count": len(past_events),
            },
            "five_day_outlook": {
                "upcoming_events": upcoming_events,
                "event_count": len(upcoming_events),
                "high_impact_count": len(high_impact_events),
                "moderate_impact_count": len(moderate_impact_events),
            },
            "high_impact_events": high_impact_events,
            "weekly_outlook": {
                "gold_bias": gold_bias,
                "gold_bullish_factors": gold_bullish_count,
                "gold_bearish_factors": gold_bearish_count,
                "us100_bias": us100_bias,
                "us100_bullish_factors": us100_bullish_count,
                "us100_bearish_factors": us100_bearish_count,
                "usd_bias": usd_bias,
                "total_news_analyzed": len(news_items),
                "gold_news_count": len(gold_news),
                "us100_news_count": len(us100_news),
                "dominant_theme": "Fed policy and inflation expectations" if any("inflation" in (e.get("event_name", "").lower()) for e in upcoming_events[:5]) else "Growth and employment data" if any("payroll" in (e.get("event_name", "").lower()) or "employment" in (e.get("event_name", "").lower()) for e in upcoming_events[:5]) else "Mixed economic signals",
                "confidence": "High" if abs(gold_bullish_count - gold_bearish_count) > 10 else "Medium" if abs(gold_bullish_count - gold_bearish_count) > 5 else "Low",
            },
        }
        await cache_set("ai:economic_analysis", json.dumps(analysis, default=str), ttl=300)
        return analysis
    except Exception as e:
        logger.error(f"get_economic_analysis failed: {e}")
        return {"error": str(e)}


@router.get("/news-intelligence")
async def get_news_intelligence():
    try:
        cached = await cache_get("ai:news_intelligence")
        if cached:
            return json.loads(cached)

        articles = await news_service.fetch_rss_feeds()

        enriched = []
        for article in articles:
            categories = _classify_news(article)
            importance = article.get("importance", 1)
            source = article.get("source", "")
            is_tier1 = source in TIER1_SOURCES
            volatility = "High" if importance >= 3 else "Medium" if importance == 2 else "Low"
            enriched.append({
                "title": article.get("title", ""),
                "summary": article.get("summary", ""),
                "url": article.get("url", ""),
                "source": source,
                "source_tier": "Tier 1" if is_tier1 else "Tier 2",
                "is_tier1": is_tier1,
                "published_at": str(article.get("published_at", "")),
                "categories": categories,
                "gold_impact": article.get("gold_impact", "neutral"),
                "us100_impact": article.get("us100_impact", "neutral"),
                "volatility": volatility,
                "confidence": importance * 25,
                "importance": importance,
                "impact_level": article.get("impact_level", "low"),
                "is_breaking": article.get("is_breaking", False),
                "affects_gold": article.get("affects_gold", False),
                "affects_us100": article.get("affects_us100", False),
            })

        tier1 = [a for a in enriched if a["is_tier1"]]
        tier2 = [a for a in enriched if not a["is_tier1"]]

        tier1.sort(key=lambda x: (x["importance"], x["confidence"]), reverse=True)
        tier2.sort(key=lambda x: (x["importance"], x["confidence"]), reverse=True)

        result = {
            "generated_at": datetime.utcnow().isoformat(),
            "tier1": tier1[:30],
            "tier2": tier2[:30],
            "total": len(enriched),
            "tier1_count": len(tier1),
            "tier2_count": len(tier2),
            "categories": {
                "gold": len([a for a in enriched if "gold" in a["categories"]]),
                "us100": len([a for a in enriched if "us100" in a["categories"]]),
                "trump": len([a for a in enriched if "trump" in a["categories"]]),
                "geopolitics": len([a for a in enriched if "geopolitics" in a["categories"]]),
                "ai_tech": len([a for a in enriched if "ai_tech" in a["categories"]]),
                "usd": len([a for a in enriched if "usd" in a["categories"]]),
            },
        }
        await cache_set("ai:news_intelligence", json.dumps(result, default=str), ttl=120)
        return result
    except Exception as e:
        logger.error(f"get_news_intelligence failed: {e}")
        return {"error": str(e), "tier1": [], "tier2": [], "total": 0}


@router.get("/dashboard-data")
async def get_dashboard_data():
    try:
        cached = await cache_get("ai:dashboard_data")
        if cached:
            return json.loads(cached)

        results = await asyncio.gather(
            market_data_service.fetch_gold_price(),
            market_data_service.fetch_us100_data(),
            market_data_service.fetch_usd_strength(),
            news_service.fetch_rss_feeds(),
            calendar_service.generate_upcoming_events(days_ahead=30),
            return_exceptions=True,
        )

        gold = results[0] if isinstance(results[0], dict) else {}
        us100 = results[1] if isinstance(results[1], dict) else {}
        usd = results[2] if isinstance(results[2], dict) else {}
        news_items = results[3] if isinstance(results[3], list) else []
        calendar = results[4] if isinstance(results[4], list) else []

        now = datetime.utcnow()

        gold_news = [n for n in news_items if n.get("affects_gold")]
        us100_news = [n for n in news_items if n.get("affects_us100")]

        gold_bull = len([n for n in gold_news if n.get("gold_impact") == "positive"])
        gold_bear = len([n for n in gold_news if n.get("gold_impact") == "negative"])
        us100_bull = len([n for n in us100_news if n.get("us100_impact") == "positive"])
        us100_bear = len([n for n in us100_news if n.get("us100_impact") == "negative"])

        gold_bias = "bullish" if gold_bull > gold_bear else "bearish" if gold_bear > gold_bull else "neutral"
        us100_bias = "bullish" if us100_bull > us100_bear else "bearish" if us100_bear > us100_bull else "neutral"

        high_impact = [n for n in news_items if n.get("impact_level") == "high"]
        trump_news = [n for n in news_items if "trump" in n.get("source", "").lower() or word_match(n.get("title", "").lower(), ["trump"])]
        geo_news = [n for n in news_items if word_match(f"{n.get('title', '')} {(n.get('summary') or '')}".lower(), GEO_KEYWORDS)]
        ai_news = [n for n in news_items if word_match(f"{n.get('title', '')} {(n.get('summary') or '')}".lower(), AI_KEYWORDS)]

        def build_drivers(news, label):
            bull = [{"title": n["title"], "source": n.get("source", ""), "url": n.get("url", "")} for n in news if n.get(f"{label}_impact") == "positive"][:5]
            bear = [{"title": n["title"], "source": n.get("source", ""), "url": n.get("url", "")} for n in news if n.get(f"{label}_impact") == "negative"][:5]
            hi = [{"title": n["title"], "source": n.get("source", ""), "url": n.get("url", "")} for n in news if n.get("impact_level") == "high"][:3]
            return {"bullish_factors": bull, "bearish_factors": bear, "high_impact": hi, "bullish_count": len(bull), "bearish_count": len(bear)}

        def build_news_cards(items, limit=5):
            return [{"title": n["title"], "summary": n.get("summary", "")[:200], "source": n.get("source", ""),
                     "url": n.get("url", ""), "gold_impact": n.get("gold_impact", "neutral"),
                     "us100_impact": n.get("us100_impact", "neutral"), "impact_level": n.get("impact_level", "low"),
                     "published_at": str(n.get("published_at", "")), "categories": _classify_news(n)} for n in items[:limit]]

        upcoming = []
        for e in calendar:
            try:
                if datetime.fromisoformat(e["date"]) > now:
                    upcoming.append(e)
            except (ValueError, KeyError):
                continue
        upcoming = upcoming[:6]

        data = {
            "generated_at": now.isoformat(),
            "prices": {"gold": gold, "us100": us100, "usd": usd},
            "biases": {
                "gold": {"direction": gold_bias, "bullish_factors": gold_bull, "bearish_factors": gold_bear,
                         "confidence": round(min(abs(gold_bull - gold_bear) * 3 + 15, 80), 1)},
                "us100": {"direction": us100_bias, "bullish_factors": us100_bull, "bearish_factors": us100_bear,
                          "confidence": round(min(abs(us100_bull - us100_bear) * 3 + 15, 80), 1)},
            },
            "driving_gold": build_drivers(gold_news, "gold"),
            "driving_us100": build_drivers(us100_news, "us100"),
            "trump": build_news_cards(trump_news, 5),
            "geopolitical": build_news_cards(geo_news, 5),
            "ai_headlines": build_news_cards(ai_news, 5),
            "high_impact": build_news_cards(high_impact, 5),
            "calendar": upcoming,
            "total_news": len(news_items),
            "high_impact_count": len(high_impact),
        }
        await cache_set("ai:dashboard_data", json.dumps(data, default=str), ttl=120)
        return data
    except Exception as e:
        logger.error(f"get_dashboard_data failed: {e}")
        return {"error": str(e), "prices": {}, "biases": {}}


@router.get("/market-context")
async def get_market_context():
    try:
        cached = await cache_get("ai:market_context")
        if cached:
            return json.loads(cached)

        results = await asyncio.gather(
            market_data_service.fetch_gold_price(),
            market_data_service.fetch_us100_data(),
            market_data_service.fetch_usd_strength(),
            news_service.fetch_rss_feeds(),
            calendar_service.generate_upcoming_events(days_ahead=30),
            return_exceptions=True,
        )

        gold = results[0] if isinstance(results[0], dict) else {}
        us100 = results[1] if isinstance(results[1], dict) else {}
        usd = results[2] if isinstance(results[2], dict) else {}
        news_items = results[3] if isinstance(results[3], list) else []
        calendar = results[4] if isinstance(results[4], list) else []

        gold_analysis = await ai_service.generate_gold_analysis(news_items, {"gold": gold})
        us100_analysis = await ai_service.generate_us100_analysis(news_items, {"us100": us100})
        sentiment = await ai_service.generate_market_sentiment(news_items)
        drivers = await ai_service.generate_asset_drivers(news_items)

        geo_news = [n for n in news_items if word_match(f"{n.get('title', '')} {(n.get('summary') or '')}".lower(), GEO_KEYWORDS)]
        trump_news = [n for n in news_items if word_match(f"{n.get('title', '')} {(n.get('summary') or '')}".lower(), TRUMP_KEYWORDS)]
        ai_news = [n for n in news_items if word_match(f"{n.get('title', '')} {(n.get('summary') or '')}".lower(), AI_KEYWORDS)]

        all_analyses = {
            "news_intelligence": {"tier1": [n for n in news_items if n.get("source") in TIER1_SOURCES], "tier2": news_items},
            "economic_analysis": {"weekly_outlook": {"gold_bias": gold_analysis.get("direction", "neutral"), "us100_bias": us100_analysis.get("direction", "neutral"), "dominant_theme": "Mixed signals"}},
            "calendar": calendar,
            "gold_analysis": gold_analysis,
            "us100_analysis": us100_analysis,
            "sentiment": sentiment,
            "trump": trump_news[:10],
            "geopolitical": geo_news[:10],
            "ai_headlines": ai_news[:10],
            "prices": {"gold": gold, "us100": us100, "usd": usd},
            "drivers": drivers,
        }
        context = market_context_engine.build_market_context(all_analyses)
        await cache_set("ai:market_context", json.dumps(context, default=str), ttl=300)
        return context
    except Exception as e:
        logger.error(f"get_market_context failed: {e}")
        return {"error": str(e)}
