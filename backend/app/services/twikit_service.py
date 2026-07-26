import asyncio
import logging
import os
from datetime import datetime
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

_client = None
_client_ready = False
_login_attempted = False


async def _get_client():
    global _client, _client_ready, _login_attempted
    if _client and _client_ready:
        return _client
    if _login_attempted:
        return None
    _login_attempted = True
    try:
        from twikit import Client
        from app.core.config import settings
        username = settings.TWIKIT_USERNAME
        email = settings.TWIKIT_EMAIL
        password = settings.TWIKIT_PASSWORD
        if not username or not email or not password:
            logger.warning("Twikit credentials not configured. Set TWIKIT_USERNAME/EMAIL/PASSWORD in .env")
            return None
        _client = Client("en-US")
        cookies_path = os.path.join(os.path.dirname(__file__), "..", "..", "twikit_cookies.json")
        if os.path.exists(cookies_path):
            try:
                _client.load_cookies(cookies_path)
                _client_ready = True
                logger.info("Twikit loaded saved cookies successfully")
                return _client
            except Exception:
                logger.info("Twikit cookies expired, re-logging in")
        await _client.login(
            auth_info_1=username,
            auth_info_2=email,
            password=password,
        )
        _client.save_cookies(cookies_path)
        _client_ready = True
        logger.info("Twikit Twitter scraper logged in successfully")
        return _client
    except Exception as e:
        logger.warning(f"Twikit login failed: {e}")
        _client_ready = False
        return None


async def search_tweets(query: str, count: int = 20) -> List[Dict]:
    client = await _get_client()
    if not client:
        return []
    try:
        tweets = await client.search_tweet(query, "Latest")
        results = []
        for tweet in tweets[:count]:
            results.append({
                "id": tweet.id,
                "text": tweet.text,
                "created_at": tweet.created_at or "",
                "author": tweet.user.name if tweet.user else "unknown",
                "username": tweet.user.screen_name if tweet.user else "unknown",
                "retweets": tweet.favorite_count or 0,
                "likes": tweet.favorite_count or 0,
                "engagement": (tweet.favorite_count or 0) + (tweet.retweet_count or 0),
                "url": f"https://x.com/{tweet.user.screen_name}/status/{tweet.id}" if tweet.user else "",
            })
        return results
    except Exception as e:
        logger.warning(f"Twikit search failed for '{query}': {e}")
        return []


async def get_user_tweets(username: str, count: int = 5) -> List[Dict]:
    client = await _get_client()
    if not client:
        return []
    try:
        user = await client.get_user_by_screen_name(username)
        if not user:
            return []
        tweets = await client.get_user_tweets(user.id, "Tweets")
        results = []
        for tweet in tweets[:count]:
            results.append({
                "id": tweet.id,
                "text": tweet.text,
                "created_at": tweet.created_at or "",
                "author": username,
                "username": username,
                "likes": tweet.favorite_count or 0,
                "retweets": tweet.retweet_count or 0,
                "engagement": (tweet.favorite_count or 0) + (tweet.retweet_count or 0),
                "url": f"https://x.com/{username}/status/{tweet.id}",
            })
        return results
    except Exception as e:
        logger.warning(f"Twikit get_user_tweets failed for @{username}: {e}")
        return []


async def get_trump_tweets(count: int = 5) -> List[Dict]:
    return await get_user_tweets("realDonaldTrump", count)


SEARCH_QUERIES = [
    ("gold xauusd bullion precious metal safe haven", "gold"),
    ("nasdaq ndx us100 tech stocks", "us100"),
    ("federal reserve fomc powell interest rate", "fed"),
    ("trump tariff trade war executive order", "trump"),
    ("war conflict sanctions geopolitical military", "geopolitics"),
    ("inflation CPI NFP gdp economic data", "economy"),
    ("dollar DXY forex currency market", "usd"),
    ("breaking market urgent financial news", "breaking"),
]

_positive_kw = ["surge", "rally", "gain", "bull", "strong", "boom", "soar", "record", "beat", "growth", "up", "high", "buy"]
_negative_kw = ["crash", "fall", "drop", "bear", "weak", "slump", "plunge", "tumble", "sell-off", "miss", "down", "low", "crisis", "fear"]


async def get_social_sentiment() -> Dict:
    all_tweets = []
    for query, category in SEARCH_QUERIES:
        tweets = await search_tweets(f"{query} lang:en", 5)
        for t in tweets:
            t["category"] = category
        all_tweets.extend(tweets)
        await asyncio.sleep(1)

    seen = set()
    unique = []
    for t in all_tweets:
        if t["id"] not in seen:
            seen.add(t["id"])
            unique.append(t)

    pos = 0
    neg = 0
    for t in unique:
        text = t["text"].lower()
        p = sum(1 for w in _positive_kw if w in text)
        n = sum(1 for w in _negative_kw if w in text)
        if p > n:
            pos += 1
        elif n > p:
            neg += 1

    total = max(pos + neg, 1)
    bias = "bullish" if pos > neg else "bearish" if neg > pos else "neutral"

    return {
        "available": True,
        "source": "twikit (free scraper)",
        "generated_at": datetime.utcnow().isoformat(),
        "total_tweets": len(unique),
        "sentiment": {
            "bias": bias,
            "bullish_count": pos,
            "bearish_count": neg,
            "neutral_count": len(unique) - pos - neg,
            "bullish_pct": round(pos / total * 100, 1),
            "bearish_pct": round(neg / total * 100, 1),
        },
        "top_tweets": unique[:15],
        "queries_searched": len(SEARCH_QUERIES),
    }
