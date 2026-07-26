import httpx
import asyncio
import feedparser
import logging
import re
from datetime import datetime
from typing import List, Dict
from app.services.keywords import (
    GOLD_KEYWORDS, US100_KEYWORDS, USD_KEYWORDS, CATEGORY_MAP,
    GOLD_POSITIVE, GOLD_NEGATIVE, US100_POSITIVE, US100_NEGATIVE,
    HIGH_IMPACT_KEYWORDS, MODERATE_IMPACT_KEYWORDS, TIER1_SOURCES,
    word_match, word_count,
)

logger = logging.getLogger(__name__)

RSS_FEEDS = {
    "FinancialJuice": "https://news.google.com/rss/search?q=financial+juice+markets+breaking+macro&hl=en-US&gl=US&ceid=US:en",
    "FinancialJuice Gold": "https://news.google.com/rss/search?q=financial+juice+gold+xau+commodity&hl=en-US&gl=US&ceid=US:en",
    "FinancialJuice Markets": "https://news.google.com/rss/search?q=financial+juice+stocks+nasdaq+sp500&hl=en-US&gl=US&ceid=US:en",
    "First Squawk": "https://news.google.com/rss/search?q=first+squawk+markets+breaking+news&hl=en-US&gl=US&ceid=US:en",
    "First Squawk Macro": "https://news.google.com/rss/search?q=first+squawk+federal+reserve+treasury+yield&hl=en-US&gl=US&ceid=US:en",
    "First Squawk Gold": "https://news.google.com/rss/search?q=first+squawk+gold+xau+commodity&hl=en-US&gl=US&ceid=US:en",
    "First Squawk Geopolitics": "https://news.google.com/rss/search?q=first+squawk+geopolitics+war+middle+east&hl=en-US&gl=US&ceid=US:en",
    "Gold": "https://news.google.com/rss/search?q=gold+price+XAU+USD&hl=en-US&gl=US&ceid=US:en",
    "US100": "https://news.google.com/rss/search?q=NASDAQ+100+NDX+tech+stocks&hl=en-US&gl=US&ceid=US:en",
    "Federal Reserve": "https://news.google.com/rss/search?q=federal+reserve+interest+rate+FOMC+powell&hl=en-US&gl=US&ceid=US:en",
    "US Dollar": "https://news.google.com/rss/search?q=US+dollar+DXY+currency&hl=en-US&gl=US&ceid=US:en",
    "Trump Policy": "https://news.google.com/rss/search?q=Trump+tariffs+trade+policy+executive+order&hl=en-US&gl=US&ceid=US:en",
    "Trump X Tweets": "https://news.google.com/rss/search?q=Trump+tweet+X+post+statement+social+media&hl=en-US&gl=US&ceid=US:en",
    "Trump Finance": "https://news.google.com/rss/search?q=Trump+tariffs+trade+economy+stocks+market+impact&hl=en-US&gl=US&ceid=US:en",
    "Trump Executive": "https://news.google.com/rss/search?q=Trump+executive+order+policy+regulation+business&hl=en-US&gl=US&ceid=US:en",
    "US Inflation": "https://news.google.com/rss/search?q=US+CPI+inflation+employment+NFP&hl=en-US&gl=US&ceid=US:en",
    "Bond Yields": "https://news.google.com/rss/search?q=treasury+bond+yield+10year+rate&hl=en-US&gl=US&ceid=US:en",
    "Tech Earnings": "https://news.google.com/rss/search?q=tech+earnings+apple+microsoft+nvidia+earnings&hl=en-US&gl=US&ceid=US:en",
    "AI Tech": "https://news.google.com/rss/search?q=nvidia+microsoft+openai+google+meta+apple+ai+chip&hl=en-US&gl=US&ceid=US:en",
    "Geopolitics": "https://news.google.com/rss/search?q=war+conflict+sanctions+geopolitics+US+military&hl=en-US&gl=US&ceid=US:en",
    "Middle East": "https://news.google.com/rss/search?q=middle+east+war+iran+israel+oil+supply&hl=en-US&gl=US&ceid=US:en",
    "China Trade": "https://news.google.com/rss/search?q=china+trade+tariffs+US+relations+taiwan&hl=en-US&gl=US&ceid=US:en",
    "ForexFactory": "https://news.google.com/rss/search?q=forex+factory+USD+data+economic&hl=en-US&gl=US&ceid=US:en",
}

_NEWS_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
_TIMEOUT = httpx.Timeout(20.0, connect=10.0)

NEGATION_WORDS = {"not", "no", "never", "unlikely", "won't", "isn't", "aren't", "wasn't", "doesn't", "didn't", "can't", "cannot", "barely", "hardly"}


def _is_negated(text: str, word: str) -> bool:
    idx = text.find(word)
    if idx == -1:
        return False
    preceding = text[max(0, idx - 40):idx].split()
    return any(neg in preceding[-3:] for neg in NEGATION_WORDS if preceding)


def _normalize_title(title: str) -> str:
    t = re.sub(r'\s+', ' ', title.lower().strip())
    t = re.sub(r'[^a-z0-9\s]', '', t)
    return t


class NewsService:
    async def fetch_rss_feeds(self) -> List[Dict]:
        all_articles = []
        async with httpx.AsyncClient(timeout=_TIMEOUT, follow_redirects=True, headers=_NEWS_HEADERS, verify=False) as client:
            tasks = [self._fetch_single_feed(client, name, url) for name, url in RSS_FEEDS.items()]
            results = await asyncio.gather(*tasks, return_exceptions=True)
        for result in results:
            if isinstance(result, list):
                all_articles.extend(result)

        if not all_articles:
            logger.error("ALL RSS feeds failed. No articles to return.")
            raise Exception("All RSS feeds failed - unable to fetch any news articles")

        before_dedup = len(all_articles)
        all_articles = self._deduplicate(all_articles)
        logger.info(f"Fetched {before_dedup} articles, deduplicated to {len(all_articles)} unique articles")
        return all_articles

    def _deduplicate(self, articles: List[Dict]) -> List[Dict]:
        seen_urls = set()
        seen_titles = set()
        unique = []
        for a in articles:
            url = a.get("url", "")
            if url and url in seen_urls:
                continue
            title_norm = _normalize_title(a.get("title", ""))
            if title_norm and title_norm in seen_titles:
                continue
            if url:
                seen_urls.add(url)
            if title_norm:
                seen_titles.add(title_norm)
            unique.append(a)
        return unique

    async def _fetch_single_feed(self, client: httpx.AsyncClient, source_name: str, url: str) -> List[Dict]:
        try:
            resp = await client.get(url)
            resp.raise_for_status()
            feed = feedparser.parse(resp.text)
            articles = []
            for entry in feed.entries[:20]:
                published = None
                if hasattr(entry, "published_parsed") and entry.published_parsed:
                    published = datetime(*entry.published_parsed[:6])
                elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                    published = datetime(*entry.updated_parsed[:6])

                title = entry.get("title", "")
                summary = entry.get("summary", "")
                text = f"{title} {summary}".lower()
                tags = self._extract_tags(text)
                category = self._determine_category(text)

                affects_gold = self._check_affects_gold(text)
                affects_us100 = self._check_affects_us100(text)

                gold_impact, gold_impact_score = self._compute_impact(text, GOLD_POSITIVE, GOLD_NEGATIVE)
                us100_impact, us100_impact_score = self._compute_impact(text, US100_POSITIVE, US100_NEGATIVE)
                sentiment_score = self._simple_sentiment(text)
                sentiment_label = "positive" if sentiment_score > 0.1 else "negative" if sentiment_score < -0.1 else "neutral"
                importance = self._determine_importance(text, source_name)
                impact_level = self._get_impact_level(text, importance)
                is_trump = "trump" in source_name.lower() or word_match(text, ["trump"])

                articles.append({
                    "title": title,
                    "summary": summary[:800] if summary else None,
                    "url": entry.get("link", ""),
                    "source": source_name,
                    "author": entry.get("author"),
                    "category": category,
                    "tags": tags,
                    "affects_gold": affects_gold,
                    "affects_us100": affects_us100,
                    "sentiment_score": round(sentiment_score, 3),
                    "sentiment_label": sentiment_label,
                    "gold_impact": gold_impact,
                    "gold_impact_score": round(gold_impact_score, 3),
                    "us100_impact": us100_impact,
                    "us100_impact_score": round(us100_impact_score, 3),
                    "immediate_impact": gold_impact,
                    "short_term_impact": gold_impact,
                    "long_term_impact": "neutral",
                    "importance": importance,
                    "impact_level": impact_level,
                    "is_breaking": importance >= 3,
                    "is_trump": is_trump,
                    "published_at": published or datetime.utcnow(),
                    "fetched_at": datetime.utcnow(),
                })
            return articles
        except Exception as e:
            logger.warning(f"Failed to fetch RSS feed '{source_name}': {e}")
            return []

    def _extract_tags(self, text: str) -> List[str]:
        tags = []
        all_kw = [
            "gold", "silver", "oil", "bitcoin", "fed", "inflation", "recession",
            "tariff", "sanctions", "war", "china", "iran", "israel", "nfp", "cpi",
            "gdp", "interest rate", "fomc", "treasury", "dollar", "nasdaq", "s&p",
            "tech", "earnings", "nvidia", "apple", "microsoft", "geopolitics",
            "middle east", "ai", "semiconductor", "trump", "powell",
        ]
        for kw in all_kw:
            if re.search(r'\b' + re.escape(kw) + r'\b', text):
                tags.append(kw)
                if len(tags) >= 5:
                    break
        return tags

    def _determine_category(self, text: str) -> str:
        scores = {}
        for cat, keywords in CATEGORY_MAP.items():
            scores[cat] = sum(1 for kw in keywords if re.search(r'\b' + re.escape(kw) + r'\b', text))
        if max(scores.values()) > 0:
            return max(scores, key=scores.get)
        return "General"

    def _check_affects_gold(self, text: str) -> bool:
        specific = ["gold", "xau", "bullion", "precious metal", "safe haven", "xauusd", "gold price"]
        if word_match(text, specific):
            return True
        return word_count(text, GOLD_KEYWORDS) >= 2

    def _check_affects_us100(self, text: str) -> bool:
        specific = ["nasdaq", "ndx", "nasdaq 100", "tech stock"]
        if word_match(text, specific):
            return True
        return word_count(text, US100_KEYWORDS) >= 2

    def _compute_impact(self, text: str, positive_kw: list, negative_kw: list) -> tuple:
        pos = 0
        neg = 0
        for kw in positive_kw:
            if re.search(r'\b' + re.escape(kw) + r'\b', text):
                if not _is_negated(text, kw):
                    pos += 1
                else:
                    neg += 1
        for kw in negative_kw:
            if re.search(r'\b' + re.escape(kw) + r'\b', text):
                if not _is_negated(text, kw):
                    neg += 1
                else:
                    pos += 1
        if pos > neg:
            return ("positive", min(0.3 + pos * 0.12, 1.0))
        elif neg > pos:
            return ("negative", max(-0.3 - neg * 0.12, -1.0))
        return ("neutral", 0.0)

    def _determine_importance(self, text: str, source: str) -> int:
        if source in TIER1_SOURCES:
            return 3
        if any(re.search(r'\b' + re.escape(kw) + r'\b', text) for kw in HIGH_IMPACT_KEYWORDS):
            return 3
        if any(re.search(r'\b' + re.escape(kw) + r'\b', text) for kw in MODERATE_IMPACT_KEYWORDS):
            return 2
        return 1

    def _get_impact_level(self, text: str, importance: int) -> str:
        if importance >= 3:
            return "high"
        elif importance >= 2:
            return "moderate"
        return "low"

    def _simple_sentiment(self, text: str) -> float:
        positive = ["surge", "rally", "gain", "rise", "bull", "strong", "boom",
                     "positive", "record high", "soar", "jump", "climb", "recovery",
                     "outperform", "beat", "growth", "expansion", "momentum"]
        negative = ["crash", "fall", "drop", "decline", "bear", "weak", "slump",
                     "negative", "plunge", "tumble", "recession", "crisis", "fear",
                     "sell-off", "miss", "slowdown", "contraction", "lose"]
        pos_count = 0
        neg_count = 0
        for w in positive:
            if re.search(r'\b' + re.escape(w) + r'\b', text):
                if _is_negated(text, w):
                    neg_count += 1
                else:
                    pos_count += 1
        for w in negative:
            if re.search(r'\b' + re.escape(w) + r'\b', text):
                if _is_negated(text, w):
                    pos_count += 1
                else:
                    neg_count += 1
        total = pos_count + neg_count
        if total == 0:
            return 0.0
        return round((pos_count - neg_count) / total, 3)


news_service = NewsService()
