from datetime import datetime, timedelta
from typing import Dict, List
import re


def _match_any(text: str, keywords: list) -> bool:
    return any(re.search(r'\b' + re.escape(kw) + r'\b', text) for kw in keywords)


def time_decay_weight(published_at: datetime, half_life_hours: float = 4.0) -> float:
    now = datetime.utcnow()
    if not published_at or not isinstance(published_at, datetime):
        return 0.5
    hours = max((now - published_at).total_seconds() / 3600, 0)
    return max(0.1, 2 ** (-hours / half_life_hours))


class AIAnalysisService:
    async def generate_gold_analysis(self, news_items: List[Dict], market_data: Dict) -> Dict:
        gold = market_data.get("gold", {})
        price = gold.get("current_price", 0)
        if not price:
            from fastapi import HTTPException
            raise HTTPException(status_code=502, detail="Gold price data unavailable")

        gold_news = [n for n in news_items if n.get("affects_gold")]
        bull_weighted = 0
        bear_weighted = 0
        for n in gold_news:
            w = time_decay_weight(n.get("published_at"))
            if n.get("gold_impact") == "positive":
                bull_weighted += w
            elif n.get("gold_impact") == "negative":
                bear_weighted += w

        total = max(bull_weighted + bear_weighted, 0.01)
        bull_count = len([n for n in gold_news if n.get("gold_impact") == "positive"])
        bear_count = len([n for n in gold_news if n.get("gold_impact") == "negative"])
        direction = "bullish" if bull_weighted > bear_weighted else "bearish" if bear_weighted > bull_weighted else "neutral"
        confidence = round(min(abs(bull_weighted - bear_weighted) / total * 60 + 15, 80), 1)

        price_f = float(price)
        pivot = (gold.get("high_price", price_f) + gold.get("low_price", price_f) + price_f) / 3

        return {
            "analysis_type": "gold_comprehensive",
            "symbol": "XAUUSD",
            "headline": f"Gold {direction.upper()} ({confidence}% confidence)",
            "summary": f"Gold at ${price_f:.2f}. {bull_count} bullish vs {bear_count} bearish articles.",
            "price": round(price_f, 2),
            "daily_change": gold.get("daily_change", 0),
            "daily_change_pips": round((gold.get("daily_change", 0) or 0) / 0.10, 1),
            "direction": direction,
            "bullish_score": round(bull_weighted / total * 100, 1),
            "bearish_score": round(bear_weighted / total * 100, 1),
            "confidence_score": confidence,
            "short_term_outlook": f"Gold at ${price_f:.2f}. {direction.capitalize()} bias.",
            "key_factors": {
                "bullish": [n.get("title", "") for n in gold_news if n.get("gold_impact") == "positive"][:5],
                "bearish": [n.get("title", "") for n in gold_news if n.get("gold_impact") == "negative"][:5],
            },
            "support_resistance": {
                "support": [round(pivot - (price_f - gold.get("low_price", price_f)) * 0.5, 2), round(pivot - (price_f - gold.get("low_price", price_f)), 2)],
                "resistance": [round(pivot + (gold.get("high_price", price_f) - price_f) * 0.5, 2), round(pivot + (gold.get("high_price", price_f) - price_f), 2)],
            },
            "model_used": "multi_factor_v2",
            "generated_at": datetime.utcnow().isoformat(),
        }

    async def generate_us100_analysis(self, news_items: List[Dict], market_data: Dict) -> Dict:
        us100 = market_data.get("us100", {})
        price = us100.get("current_price", 0)
        if not price:
            from fastapi import HTTPException
            raise HTTPException(status_code=502, detail="US100 price unavailable")

        us100_news = [n for n in news_items if n.get("affects_us100")]
        bull_weighted = 0
        bear_weighted = 0
        for n in us100_news:
            w = time_decay_weight(n.get("published_at"))
            if n.get("us100_impact") == "positive":
                bull_weighted += w
            elif n.get("us100_impact") == "negative":
                bear_weighted += w

        total = max(bull_weighted + bear_weighted, 0.01)
        bull_count = len([n for n in us100_news if n.get("us100_impact") == "positive"])
        bear_count = len([n for n in us100_news if n.get("us100_impact") == "negative"])
        direction = "bullish" if bull_weighted > bear_weighted else "bearish" if bear_weighted > bull_weighted else "neutral"
        confidence = round(min(abs(bull_weighted - bear_weighted) / total * 60 + 15, 80), 1)

        price_f = float(price)
        pivot = (us100.get("high_price", price_f) + us100.get("low_price", price_f) + price_f) / 3

        return {
            "analysis_type": "us100_comprehensive",
            "symbol": "US100",
            "headline": f"US100 {direction.upper()} ({confidence}% confidence)",
            "summary": f"NASDAQ 100 at {price_f:.2f}. {bull_count} bullish vs {bear_count} bearish articles.",
            "price": round(price_f, 2),
            "daily_change": us100.get("daily_change", 0),
            "daily_change_pips": us100.get("daily_change", 0),
            "direction": direction,
            "bullish_score": round(bull_weighted / total * 100, 1),
            "bearish_score": round(bear_weighted / total * 100, 1),
            "confidence_score": confidence,
            "short_term_outlook": f"US100 at {price_f:.2f}. {direction.capitalize()} bias.",
            "key_factors": {
                "bullish": [n.get("title", "") for n in us100_news if n.get("us100_impact") == "positive"][:5],
                "bearish": [n.get("title", "") for n in us100_news if n.get("us100_impact") == "negative"][:5],
            },
            "support_resistance": {
                "support": [round(pivot - (price_f - us100.get("low_price", price_f)) * 0.5, 2), round(pivot - (price_f - us100.get("low_price", price_f)), 2)],
                "resistance": [round(pivot + (us100.get("high_price", price_f) - price_f) * 0.5, 2), round(pivot + (us100.get("high_price", price_f) - price_f), 2)],
            },
            "generated_at": datetime.utcnow().isoformat(),
        }

    async def generate_asset_drivers(self, news_items: List[Dict]) -> Dict:
        now = datetime.utcnow()
        one_hour_ago = now - timedelta(hours=1)

        gold_bullish, gold_bearish, us100_bullish, us100_bearish = [], [], [], []
        gold_high, us100_high = [], []

        for article in news_items:
            t = article.get("title", "")
            pub = article.get("published_at", now)
            recent = isinstance(pub, datetime) and pub > one_hour_ago
            imp = article.get("impact_level", "low")
            w = time_decay_weight(pub)

            if article.get("affects_gold"):
                e = {"title": t, "source": article.get("source", ""), "recent": recent, "impact_level": imp, "url": article.get("url", ""), "weight": round(w, 2)}
                if article.get("gold_impact") == "positive":
                    gold_bullish.append(e)
                else:
                    gold_bearish.append(e)
                if imp == "high":
                    gold_high.append(e)

            if article.get("affects_us100"):
                e = {"title": t, "source": article.get("source", ""), "recent": recent, "impact_level": imp, "url": article.get("url", ""), "weight": round(w, 2)}
                if article.get("us100_impact") == "positive":
                    us100_bullish.append(e)
                else:
                    us100_bearish.append(e)
                if imp == "high":
                    us100_high.append(e)

        def sort_key(x):
            order = {"high": 0, "moderate": 1, "low": 2}
            return (order.get(x.get("impact_level", "low"), 3), not x.get("recent", False))

        return {
            "gold": {
                "bullish_factors": sorted(gold_bullish, key=sort_key)[:5],
                "bearish_factors": sorted(gold_bearish, key=sort_key)[:5],
                "high_impact": gold_high[:3],
                "bullish_count": len(gold_bullish),
                "bearish_count": len(gold_bearish),
            },
            "us100": {
                "bullish_factors": sorted(us100_bullish, key=sort_key)[:5],
                "bearish_factors": sorted(us100_bearish, key=sort_key)[:5],
                "high_impact": us100_high[:3],
                "bullish_count": len(us100_bullish),
                "bearish_count": len(us100_bearish),
            },
            "generated_at": now.isoformat(),
        }

    async def generate_news_impact(self, article: Dict) -> Dict:
        gi = article.get("gold_impact", "neutral")
        ui = article.get("us100_impact", "neutral")
        return {
            "gold_impact": gi,
            "gold_impact_score": article.get("gold_impact_score", 0),
            "us100_impact": ui,
            "us100_impact_score": article.get("us100_impact_score", 0),
            "confidence": article.get("importance", 1) * 25,
            "reasoning": f"Classified by news intelligence engine. Gold: {gi}, US100: {ui}.",
        }

    async def generate_market_sentiment(self, news_items: List[Dict]) -> Dict:
        bull_w = bear_w = neutral_w = 0
        for n in news_items:
            w = time_decay_weight(n.get("published_at"))
            label = n.get("sentiment_label", "neutral")
            if label == "positive":
                bull_w += w
            elif label == "negative":
                bear_w += w
            else:
                neutral_w += w

        total = max(bull_w + bear_w + neutral_w, 0.01)
        net = round((bull_w - bear_w) / total, 3)
        weighted = round(((bull_w - bear_w) * 0.5) / total, 3)
        bias = "bullish" if weighted > 0.05 else "bearish" if weighted < -0.05 else "neutral"

        return {"overall": {"bias": bias, "weighted_sentiment": weighted, "net_sentiment": net}, "gold": {"bias": bias}, "us100": {"bias": bias}}

    async def chat_with_ai(self, message: str, context: Dict) -> str:
        m = message.lower()
        gp = context.get("gold_price", 0)
        gc = context.get("gold_change", 0)
        up = context.get("us100_price", 0)
        uc = context.get("us100_change", 0)

        if _match_any(m, ["gold", "xau"]):
            return f"Gold at ${gp:.2f} ({gc:+.2f}). Watch Fed, geopolitics, and dollar strength for direction."
        if _match_any(m, ["us100", "nasdaq", "ndx"]):
            return f"US100 at {up:.2f} ({uc:+.2f}). Earnings, tariffs, and AI sector developments are key drivers."
        if _match_any(m, ["fed", "fomc", "interest rate"]):
            return "Fed: Dovish = bullish gold & US100. Hawkish = headwind for both assets."
        if _match_any(m, ["war", "geopolitics", "conflict"]):
            return "Geopolitical tensions: bullish gold (safe-haven demand), bearish US100 (uncertainty)."
        if _match_any(m, ["trump", "tariff"]):
            return "Trump tariffs: bullish gold (uncertainty), bearish US100 (trade disruption risk)."
        if _match_any(m, ["dollar", "usd", "dxy"]):
            return "Strong dollar: bearish gold (inverse), mixed for US100. Weak dollar supports gold."
        if _match_any(m, ["inflation", "cpi", "pce"]):
            return "High inflation: initially bearish gold (rate hike expectations), but sustained inflation supports gold."
        return "Ask about: Gold, US100, Fed, geopolitics, tariffs, inflation, USD."


ai_service = AIAnalysisService()
