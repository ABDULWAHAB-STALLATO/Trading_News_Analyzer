import re

NEGATION_WORDS = {"not", "no", "never", "unlikely", "won't", "isn't", "aren't", "wasn't", "doesn't", "didn't", "can't", "cannot", "barely", "hardly", "seldom", "neither", "nor"}

GOLD_KEYWORDS = [
    "gold", "xau", "bullion", "precious metal", "safe haven", "fed", "inflation",
    "dollar", "sanctions", "recession", "treasury", "geopolitics",
    "central bank", "interest rate", "fomc", "dovish", "hawkish", "crisis",
    "gold price", "xauusd", "commodity", "hedge", "safe-haven",
]

US100_KEYWORDS = [
    "nasdaq", "tech", "earnings", "apple", "microsoft", "nvidia", "s&p",
    "economy", "gdp", "consumer", "tariffs", "semiconductor",
    "artificial intelligence", "big tech", "growth",
    "ndx", "nasdaq 100", "tech stock",
]

USD_KEYWORDS = [
    "dollar", "dxy", "usd", "forex", "currency", "exchange rate",
    "greenback", "buck", "fed funds", "reserve currency",
]

GOLD_POSITIVE = [
    "rate cut", "dovish", "inflation rise", "geopolitical tension", "safe haven",
    "dollar weak", "sanctions", "war", "crisis", "recession", "qe", "central bank buying",
    "gold surge", "safe-haven bid", "bullion rally", "physical demand",
    "fear", "uncertainty", "flight to safety", "yield decline",
]
GOLD_NEGATIVE = [
    "rate hike", "hawkish", "dollar strong", "risk on", "equity rally",
    "positive data", "strong employment", "economic growth", "gold sell-off",
    "profit-taking", "dollar rally", "risk appetite", "yields rise",
]

US100_POSITIVE = [
    "strong earnings", "beat expectations", "revenue growth", "ai boom",
    "rate cut", "dovish", "consumer confidence", "economic growth", "bull market",
    "tech rally", "buyback", "outperform", "record high", "guidance raised",
]
US100_NEGATIVE = [
    "earnings miss", "revenue decline", "tariff", "trade war", "regulation",
    "rate hike", "hawkish", "recession", "sell-off", "crash", "weak guidance",
    "tech sell-off", "growth scare", "layoffs", "downgrade",
]

USD_POSITIVE = [
    "dollar strong", "rate hike", "hawkish", "safe haven bid", "strong data",
    "yield rise", "capital inflow", "flight to safety", "risk off",
]
USD_NEGATIVE = [
    "dollar weak", "rate cut", "dovish", "weak data", "yield decline",
    "capital outflow", "risk on", "equity rally",
]

HIGH_IMPACT_KEYWORDS = ["breaking", "urgent", "emergency", "fomc", "fed", "war", "crash",
                         "crisis", "nuclear", "missile", "invasion", "attack", "sanctions",
                         "rate decision", "nfp", "cpi", "gdp", "powell", "trump tariff"]
MODERATE_IMPACT_KEYWORDS = ["rate", "inflation", "gdp", "earnings", "revenue", "guidance",
                              "outlook", "forecast", "data", "report", "index", "pmi"]

TIER1_SOURCES = [
    "FinancialJuice", "FinancialJuice Gold", "FinancialJuice Markets",
    "First Squawk", "First Squawk Macro", "First Squawk Gold", "First Squawk Geopolitics",
]

TRUMP_KEYWORDS = ["trump", "tariff", "trade war", "executive order", "trade policy", "sanctions", "import"]
GEO_KEYWORDS = ["war", "conflict", "israel", "iran", "russia", "ukraine", "china", "taiwan", "nato", "military", "missile", "nuclear", "sanctions", "middle east"]
AI_KEYWORDS = ["nvidia", "microsoft", "openai", "google", "meta", "apple", "amazon", "amd", "broadcom", "tsmc", "chip", "gpu", "ai model", "semiconductor"]

CATEGORY_MAP = {
    "Gold": ["gold", "xau", "bullion", "precious metal"],
    "US100": ["nasdaq", "tech", "earnings", "semiconductor"],
    "Fed": ["fed", "fomc", "interest rate", "monetary policy", "central bank", "dovish", "hawkish"],
    "USD": ["dollar", "dxy", "currency", "forex"],
    "Trump": ["trump", "tariff", "trade policy", "executive order"],
    "Inflation": ["cpi", "inflation", "ppi", "pce"],
    "Bonds": ["treasury", "bond", "yield", "debt"],
    "Geopolitics": ["war", "conflict", "sanctions", "military", "geopolitics", "nato"],
    "Middle East": ["middle east", "iran", "israel", "gaza", "oil supply"],
    "US Economy": ["gdp", "recession", "consumer", "employment", "retail"],
    "China Trade": ["china", "trade", "tariff", "us-china"],
    "Tech Earnings": ["earnings", "apple", "microsoft", "nvidia", "meta", "google", "amazon"],
}

CATEGORY_FROM_TITLE = {
    "cpi": "Inflation", "inflation": "Inflation", "interest rate": "Interest Rate",
    "fed": "Interest Rate", "fomc": "Interest Rate", "employment": "Employment",
    "non-farm": "Employment", "nfp": "Employment", "unemployment": "Employment",
    "payrolls": "Employment", "gdp": "GDP", "pmi": "PMI", "manufacturing": "PMI",
    "services": "PMI", "retail": "Consumer", "consumer": "Consumer",
    "housing": "Housing", "building": "Housing", "trade": "Trade",
    "treasury": "Bonds", "bond": "Bonds", "crude": "Energy", "oil": "Energy",
}

GOLD_IMPACT_CALENDAR = {
    "Interest Rate": "negative", "Inflation": "positive", "Employment": "negative",
    "GDP": "negative", "PMI": "neutral", "Consumer": "neutral", "Housing": "neutral",
    "Business": "neutral", "Energy": "neutral", "Bonds": "neutral",
}


def word_match(text: str, keywords: list) -> bool:
    return any(re.search(r'\b' + re.escape(kw) + r'\b', text) for kw in keywords)


def word_count(text: str, keywords: list) -> int:
    return sum(1 for kw in keywords if re.search(r'\b' + re.escape(kw) + r'\b', text))


def is_negated(text: str, word: str) -> bool:
    idx = text.find(word)
    if idx == -1:
        return False
    preceding = text[max(0, idx - 40):idx].split()
    return any(neg in preceding[-3:] for neg in NEGATION_WORDS if preceding)
