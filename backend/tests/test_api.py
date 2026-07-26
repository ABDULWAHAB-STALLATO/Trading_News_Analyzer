import pytest
import asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_root(client):
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "FUNDA" in data["message"]


@pytest.mark.asyncio
async def test_market_data(client):
    response = await client.get("/api/v1/market/gold")
    assert response.status_code == 200
    data = response.json()
    assert "current_price" in data


@pytest.mark.asyncio
async def test_news_endpoint(client):
    response = await client.get("/api/v1/news/")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_ai_sentiment(client):
    response = await client.get("/api/v1/ai/sentiment")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_ai_gold_analysis(client):
    response = await client.get("/api/v1/ai/gold-analysis")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_calendar(client):
    response = await client.get("/api/v1/ai/calendar")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
