import asyncio
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from unittest.mock import patch, AsyncMock
import httpx
import pytest
from backend.stock_service import _fetch_one, get_candidates, get_stock_data

_MOCK_DATA = {
    "ticker": "AAPL", "name": "Apple Inc.",
    "current_price": 150.0, "change_percent": 1.5,
    "per": 25.0, "beta": 1.2,
    "market_cap": 2_000_000_000_000,
    "week_52_high": 180.0, "week_52_low": 120.0,
}


def test_get_candidates_ai_semiconductors():
    candidates = get_candidates(["AI_Semiconductors"])
    assert len(candidates) > 0
    assert "AAPL" in candidates


def test_get_candidates_deduplicates():
    candidates = get_candidates(["AI_Semiconductors", "AI_Semiconductors"])
    assert len(candidates) == len(set(candidates))


def test_get_candidates_multiple_sectors():
    ai    = get_candidates(["AI_Semiconductors"])
    cloud = get_candidates(["Cloud_SaaS"])
    both  = get_candidates(["AI_Semiconductors", "Cloud_SaaS"])
    assert len(both) <= len(ai) + len(cloud)


def test_get_candidates_interleaves_sectors():
    ai    = get_candidates(["AI_Semiconductors"])
    cloud = get_candidates(["Cloud_SaaS"])
    both  = get_candidates(["AI_Semiconductors", "Cloud_SaaS"])
    assert both[:4] == [ai[0], cloud[0], ai[1], cloud[1]]


def _fetch_with(handler):
    async def run():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            return await _fetch_one(client, "AAPL")
    return asyncio.run(run())


def test_fetch_one_rejects_http_error():
    with pytest.raises(httpx.HTTPStatusError):
        _fetch_with(lambda req: httpx.Response(429, json={"error": "API limit reached"}))


def test_fetch_one_rejects_missing_price():
    with pytest.raises(ValueError):
        _fetch_with(lambda req: httpx.Response(200, json={"c": 0}))


def test_get_stock_data_returns_list():
    async def run():
        with patch("backend.stock_service._fetch_one", new=AsyncMock(return_value=_MOCK_DATA)):
            result = await get_stock_data(["AAPL"])
        assert len(result) == 1
        assert result[0]["ticker"] == "AAPL"
        assert result[0]["current_price"] == 150.0
    asyncio.run(run())


def test_get_stock_data_handles_exception():
    async def run():
        with patch("backend.stock_service._fetch_one", side_effect=Exception("Network error")):
            result = await get_stock_data(["FAKE_TICKER_XYZ"])
        assert result == []
    asyncio.run(run())
