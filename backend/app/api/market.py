from fastapi import APIRouter, Query
from fastapi import HTTPException
from app.core.cache import cache_get, cache_set
from app.services.market_data import market_data_service
import json

router = APIRouter(prefix="/market", tags=["Market Data"])


@router.get("/gold")
async def get_gold_data():
    cached = await cache_get("market:gold")
    if cached:
        return json.loads(cached)
    data = await market_data_service.fetch_gold_price()
    await cache_set("market:gold", json.dumps(data), ttl=30)
    return data


@router.get("/us100")
async def get_us100_data():
    cached = await cache_get("market:us100")
    if cached:
        return json.loads(cached)
    data = await market_data_service.fetch_us100_data()
    await cache_set("market:us100", json.dumps(data), ttl=30)
    return data


@router.get("/sp500")
async def get_sp500_data():
    cached = await cache_get("market:sp500")
    if cached:
        return json.loads(cached)
    data = await market_data_service.fetch_sp500_data()
    await cache_set("market:sp500", json.dumps(data), ttl=30)
    return data


@router.get("/usd-strength")
async def get_usd_strength():
    cached = await cache_get("market:usd")
    if cached:
        return json.loads(cached)
    data = await market_data_service.fetch_usd_strength()
    await cache_set("market:usd", json.dumps(data), ttl=60)
    return data


@router.get("/overview")
async def get_overview():
    cached = await cache_get("market:overview")
    if cached:
        return json.loads(cached)
    data = await market_data_service.fetch_market_overview()
    await cache_set("market:overview", json.dumps(data), ttl=30)
    return data


@router.get("/history/{symbol}")
async def get_history(symbol: str, interval: str = Query("1d")):
    valid_intervals = ["1m", "5m", "1h", "1d", "1w"]
    if interval not in valid_intervals:
        raise HTTPException(status_code=400, detail=f"Invalid interval. Must be one of: {valid_intervals}")

    symbol_upper = symbol.upper()
    if symbol_upper == "XAUUSD":
        return await market_data_service.fetch_gold_history(interval)
    elif symbol_upper == "US100":
        return await market_data_service.fetch_us100_history(interval)
    else:
        raise HTTPException(status_code=400, detail=f"Unknown symbol: {symbol}. Use XAUUSD or US100")
