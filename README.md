# FUNDA - Fundamental Analysis API

A full-stack AI-powered Financial Intelligence Platform specialized for Gold (XAU/USD), US100 (NASDAQ 100), and Market Analysis.

## Architecture

```
trading_news_analyzer/
├── frontend/          # Next.js 14 + TypeScript + TailwindCSS
│   ├── app/           # App Router pages
│   ├── src/           # Components, hooks, stores, lib
│   └── Dockerfile
├── backend/           # Python FastAPI
│   ├── app/           # API, models, services
│   ├── alembic/       # Database migrations
│   ├── tests/         # Unit tests
│   └── Dockerfile
├── scripts/           # Setup scripts
├── docker-compose.yml
└── .env.example
```

## Tech Stack

- **Frontend**: Next.js 14, React 18, TypeScript, TailwindCSS, Zustand
- **Backend**: Python 3.11, FastAPI, SQLAlchemy (async), Pydantic v2
- **Database**: MySQL 8.0, Redis 7
- **Real-time**: WebSocket
- **Containerization**: Docker + Docker Compose

## Quick Start

### Prerequisites

- Docker and Docker Compose installed
- 8GB RAM recommended

### Setup

**Linux/Mac:**
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

**Windows:**
```cmd
scripts\setup.bat
```

**Manual:**
```bash
cp .env.example .env
docker compose up --build -d
```

### Access

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Features

### Dashboard
- Live Gold (XAU/USD) and US100 (NASDAQ 100) prices
- Bullish/bearish bias with confidence scoring
- Driving factors (bullish/bearish news)
- Trump policy tracker
- Geopolitical risk monitor
- AI-curated headlines

### Gold Analysis Page
- Technical analysis with support/resistance levels
- AI-powered bullish/bearish scoring
- Short, medium, and long-term outlooks

### US100 Analysis Page
- NASDAQ 100 market analysis
- Key drivers and impact scoring

### News Feed
- Aggregated from 23+ Google News RSS sources
- Categories: Gold, US100, Fed, USD, Trump, Geopolitics, AI/Tech, etc.
- AI-powered impact classification (gold, US100)
- Sentiment scoring per article
- Source, category, and search filtering

### Market Sentiment
- Fear & Greed Index gauge
- Bullish/Bearish/Neutral percentages
- Weighted sentiment scoring

### Economic Calendar
- ForexFactory USD economic events
- Forecast, Previous, Actual values
- Gold impact classification
- Importance filtering (High/Medium/Low)

### News Intelligence
- Tier 1 / Tier 2 source classification
- Per-article gold, US100, and USD impact
- Volatility and confidence scoring

### Trump Policy Tracker
- Tariff and trade policy news monitoring
- Executive order tracking

### Geopolitical Risk
- War, conflict, and sanctions monitoring
- Middle East, Russia/Ukraine, China/Taiwan coverage

### Economic Analysis
- 5-day review and outlook
- Past and upcoming events
- Dominant theme identification

### Live Alerts
- Critical and warning severity levels
- Breaking news, high-impact events
- Real-time WebSocket push

### AI Chat
- Ask about gold, US100, Fed, geopolitics, tariffs
- Context-aware responses using live market data

### Settings
- Theme toggle (Dark/Light)
- Timezone, Language, Currency
- Notification preferences

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login |
| GET | `/api/v1/market/gold` | Gold price |
| GET | `/api/v1/market/us100` | US100 price |
| GET | `/api/v1/market/usd-strength` | USD strength |
| GET | `/api/v1/market/history/{symbol}` | Price history |
| GET | `/api/v1/news/` | News feed (with filters) |
| GET | `/api/v1/news/breaking` | Breaking news |
| GET | `/api/v1/news/categories` | News categories |
| GET | `/api/v1/news/sources` | News sources |
| GET | `/api/v1/ai/gold-analysis` | AI gold analysis |
| GET | `/api/v1/ai/us100-analysis` | AI US100 analysis |
| GET | `/api/v1/ai/asset-drivers` | Asset driving factors |
| GET | `/api/v1/ai/sentiment` | Market sentiment |
| GET | `/api/v1/ai/news-impact` | News impact analysis |
| GET | `/api/v1/ai/calendar` | Economic calendar |
| GET | `/api/v1/ai/trump-tracker` | Trump policy tracker |
| GET | `/api/v1/ai/geopolitical-risk` | Geopolitical risk |
| GET | `/api/v1/ai/economic-analysis` | 5-day review & outlook |
| GET | `/api/v1/ai/news-intelligence` | News intelligence (Tier 1/2) |
| GET | `/api/v1/ai/dashboard-data` | Full dashboard data |
| GET | `/api/v1/ai/market-context` | Market context engine |
| GET | `/api/v1/ai/alerts/latest` | Latest alerts |
| POST | `/api/v1/ai/chat` | AI chat |
| WS | `/ws` | Real-time market updates |

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | MySQL connection string | `mysql+aiomysql://trading_user:trading_pass123@localhost:3306/trading_news_analyzer_db` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `JWT_SECRET_KEY` | JWT signing key | (required) |
| `CORS_ORIGINS` | Allowed origins | `["http://localhost:3000"]` |

## Data Sources

The application uses freely available data:
- **Gold Price**: gold-api.com (free tier)
- **US100 Price**: Yahoo Finance
- **Exchange Rates**: open.er-api.com
- **News**: Google News RSS Feeds (23+ sources)
- **Economic Calendar**: ForexFactory (via faireconomy.media)

## Development

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

### Tests
```bash
cd backend
pytest tests/ -v
```

## License

MIT
