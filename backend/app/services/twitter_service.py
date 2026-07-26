import httpx
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from app.core.config import settings

logger = logging.getLogger(__name__)

TWITTER_SEARCH_URL = "https://api.x.com/2/tweets/search/recent"
TWITTER_STREAM_URL = "https://api.x.com/2/tweets/search/stream"

FINANCIAL_ACCOUNTS = {
    "realDonaldTrump": "Trump policy/trade tweets",
    "DeItaone": "Breaking financial news",
    "unusual_whales": "Market-moving alerts",
    "zaborhedge": "Macro/hedge fund signals",
    "FirstSquawk": "Breaking market news",
    "FinancialJuice": "Breaking financial news",
    "GoldTelegraph_": "Gold/silver alerts",
    "WatcherGuru": "Crypto/market alerts",
}

SEARCH_QUERIES = [
    "gold OR xauusd OR bullion OR precious metal",
    "nasdaq OR ndx OR us100 OR tech stocks",
    "federal reserve OR fomc OR powell OR interest rate",
    "trump tariff OR trade war OR executive order",
    "breaking market OR urgent financial",
    "war OR conflict OR sanctions OR geopolitical",
    "inflation OR CPI OR NFP OR gdp",
    "dollar OR DXY OR forex OR currency",
]

_TRENDS_CACHE = {"data": None, "timestamp": 0}
_TRENDS_TTL = 120


class TwitterService:
    def __init__(self):
        self._bearer = settings.TWITTER_BEARER_TOKEN
        self._api_key = settings.TWITTER_API_KEY
        self._api_secret = settings.TWITTER_API_SECRET
        self._access_token = settings.TWITTER_ACCESS_TOKEN
        self._access_secret = settings.TWITTER_ACCESS_SECRET
        self._available = bool(self._bearer)

    @property
    def is_available(self) -> bool:
        return self._available

    def _headers(self) -> Dict:
        return {"Authorization": f"Bearer {self._bearer}"}

    async def search_recent(self, query: str, max_results: int = 10) -> List[Dict]:
        if not self._available:
            return []
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.get(
                    TWITTER_SEARCH_URL,
                    headers=self._headers(),
                    params={
                        "query": f"{query} -is:retweet lang:en",
                        "max_results": min(max_results, 100),
                        "tweet.fields": "created_at,public_metrics,author_id,lang,context_annotations",
                        "expansions": "author_id",
                        "user.fields": "name,username,verified,public_metrics",
                    },
                )
                if resp.status_code == 429:
                    logger.warning("Twitter API rate limited")
                    return []
                resp.raise_for_status()
                data = resp.json()

                users = {u["id"]: u for u in data.get("includes", {}).get("users", [])}
                tweets = []
                for t in data.get("data", []):
                    author = users.get(t.get("author_id"), {})
                    metrics = t.get("public_metrics", {})
                    tweets.append({
                        "id": t["id"],
                        "text": t["text"],
                        "created_at": t.get("created_at", ""),
                        "author": author.get("username", "unknown"),
                        "author_name": author.get("name", "Unknown"),
                        "author_followers": author.get("public_metrics", {}).get("followers_count", 0),
                        "retweets": metrics.get("retweet_count", 0),
                        "likes": metrics.get("like_count", 0),
                        "replies": metrics.get("reply_count", 0),
                        "engagement": metrics.get("retweet_count", 0) + metrics.get("like_count", 0),
                    })
                return tweets
        except Exception as e:
            logger.warning(f"Twitter search failed for '{query}': {e}")
            return []

    async def search_financial_tweets(self, max_per_query: int = 5) -> List[Dict]:
        if not self._available:
            return []
        tasks = [self.search_recent(q, max_per_query) for q in SEARCH_QUERIES]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        all_tweets = []
        for result in results:
            if isinstance(result, list):
                all_tweets.extend(result)
        seen_ids = set()
        unique = []
        for t in all_tweets:
            if t["id"] not in seen_ids:
                seen_ids.add(t["id"])
                unique.append(t)
        unique.sort(key=lambda x: x.get("engagement", 0), reverse=True)
        return unique[:50]

    async def get_account_tweets(self, username: str, max_results: int = 5) -> List[Dict]:
        if not self._available:
            return []
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                resp = await client.get(
                    f"https://api.x.com/2/users/by/username/{username}/tweets",
                    headers=self._headers(),
                    params={
                        "max_results": min(max_results, 10),
                        "tweet.fields": "created_at,public_metrics",
                        "exclude": "retweets",
                    },
                )
                if resp.status_code == 429:
                    return []
                resp.raise_for_status()
                data = resp.json()
                tweets = []
                for t in data.get("data", []):
                    metrics = t.get("public_metrics", {})
                    tweets.append({
                        "id": t["id"],
                        "text": t["text"],
                        "created_at": t.get("created_at", ""),
                        "author": username,
                        "retweets": metrics.get("retweet_count", 0),
                        "likes": metrics.get("like_count", 0),
                        "engagement": metrics.get("retweet_count", 0) + metrics.get("like_count", 0),
                    })
                return tweets
        except Exception as e:
            logger.warning(f"Twitter account fetch failed for @{username}: {e}")
            return []

    async def get_trump_tweets(self, max_results: int = 5) -> List[Dict]:
        return await self.get_account_tweets("realDonaldTrump", max_results)

    async def get_social_sentiment(self) -> Dict:
        now = datetime.utcnow()
        if _TRENDS_CACHE["data"] and now.timestamp() - _TRENDS_CACHE["timestamp"] < _TRENDS_TTL:
            return _TRENDS_CACHE["data"]

        tweets = await self.search_financial_tweets(max_per_query=3)
        if not tweets:
            return {"available": False, "message": "Twitter API not configured or rate limited"}

        positive_keywords = ["surge", "rally", "gain", "bull", "strong", "boom", "soar", "record", "beat", "growth", "up", "high"]
        negative_keywords = ["crash", "fall", "drop", "bear", "weak", "slump", "plunge", "tumble", "sell-off", "miss", "down", "low"]

        pos_count = 0
        neg_count = 0
        for t in tweets:
            text = t["text"].lower()
            p = sum(1 for w in positive_keywords if w in text)
            n = sum(1 for w in negative_keywords if w in text)
            if p > n:
                pos_count += 1
            elif n > p:
                neg_count += 1

        total = max(pos_count + neg_count, 1)
        bias = "bullish" if pos_count > neg_count else "bearish" if neg_count > pos_count else "neutral"

        result = {
            "available": True,
            "generated_at": now.isoformat(),
            "total_tweets": len(tweets),
            "sentiment": {
                "bias": bias,
                "bullish_count": pos_count,
                "bearish_count": neg_count,
                "neutral_count": len(tweets) - pos_count - neg_count,
                "bullish_pct": round(pos_count / total * 100, 1),
                "bearish_pct": round(neg_count / total * 100, 1),
            },
            "top_tweets": tweets[:10],
            "queries_searched": len(SEARCH_QUERIES),
        }
        _TRENDS_CACHE["data"] = result
        _TRENDS_CACHE["timestamp"] = now.timestamp()
        return result


twitter_service = TwitterService()
