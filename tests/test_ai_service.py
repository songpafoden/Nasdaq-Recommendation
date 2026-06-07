import asyncio
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from unittest.mock import patch, AsyncMock, MagicMock
from backend.ai_service import build_prompt, get_recommendations, _parse_content

SAMPLE_PROFILE = {
    "scores": {
        "risk_tolerance": 6.0,
        "time_horizon": 6.0,
        "growth_preference": 6.0,
        "experience_level": 6.0,
    },
    "summary": "균형 잡힌 투자자로 적정 수준의 리스크를 감수할 수 있다.",
}

SAMPLE_STOCKS = [
    {
        "ticker": t, "name": f"{t} Inc.",
        "current_price": 100.0, "change_percent": 1.0,
        "per": 20.0, "beta": 1.0,
        "market_cap": 1_000_000_000_000,
        "week_52_high": 120.0, "week_52_low": 80.0,
    }
    for t in ["AAPL", "MSFT", "NVDA", "GOOG", "META"]
]

_MOCK_RECS = [{"ticker": t, "reason": f"{t} 추천"} for t in ["AAPL", "MSFT", "NVDA", "GOOG", "META"]]

MOCK_CLOVA_RESPONSE = {
    "result": {"message": {"content": json.dumps({"recommendations": _MOCK_RECS})}}
}


def _make_mock_client(mock_resp):
    mock_client = AsyncMock()
    mock_client.__aenter__.return_value = mock_client  # `async with client as c` → c is mock_client
    mock_client.post = AsyncMock(return_value=mock_resp)
    return mock_client


def test_build_prompt_contains_profile_summary():
    prompt = build_prompt(SAMPLE_PROFILE, SAMPLE_STOCKS)
    assert "적정 수준의 리스크" in prompt


def test_build_prompt_contains_ticker():
    prompt = build_prompt(SAMPLE_PROFILE, SAMPLE_STOCKS)
    assert "AAPL" in prompt


def test_parse_content_plain_json():
    content = '{"recommendations": [{"ticker": "AAPL", "reason": "좋음"}]}'
    assert _parse_content(content)["recommendations"][0]["ticker"] == "AAPL"


def test_parse_content_with_code_fence():
    content = '```json\n{"recommendations": [{"ticker": "AAPL", "reason": "좋음"}]}\n```'
    assert _parse_content(content)["recommendations"][0]["ticker"] == "AAPL"


def test_get_recommendations_returns_list():
    async def run():
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = MOCK_CLOVA_RESPONSE
        with patch("backend.ai_service.httpx.AsyncClient",
                   return_value=_make_mock_client(mock_resp)):
            result = await get_recommendations(SAMPLE_PROFILE, SAMPLE_STOCKS, "conservative")
        assert len(result) == 5
        assert result[0]["ticker"] == "AAPL"
        assert "reason" in result[0]
    asyncio.run(run())


def test_get_recommendations_aggressive_persona():
    async def run():
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = MOCK_CLOVA_RESPONSE
        with patch("backend.ai_service.httpx.AsyncClient",
                   return_value=_make_mock_client(mock_resp)):
            result = await get_recommendations(SAMPLE_PROFILE, SAMPLE_STOCKS, "aggressive")
        assert len(result) == 5
    asyncio.run(run())


def test_get_recommendations_raises_on_api_error():
    async def run():
        mock_resp = MagicMock()
        mock_resp.status_code = 401
        mock_resp.text = "Unauthorized"
        with patch("backend.ai_service.httpx.AsyncClient",
                   return_value=_make_mock_client(mock_resp)):
            try:
                await get_recommendations(SAMPLE_PROFILE, SAMPLE_STOCKS, "conservative")
                assert False, "예외가 발생해야 합니다"
            except RuntimeError as e:
                assert "upstream_unavailable" in str(e)
    asyncio.run(run())


def test_get_recommendations_bad_json_raises():
    async def run():
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "result": {"message": {"content": "이것은 JSON이 아닙니다"}}
        }
        with patch("backend.ai_service.httpx.AsyncClient",
                   return_value=_make_mock_client(mock_resp)):
            try:
                await get_recommendations(SAMPLE_PROFILE, SAMPLE_STOCKS, "conservative")
                assert False, "예외가 발생해야 합니다"
            except RuntimeError as e:
                assert "upstream_bad_response" in str(e)
    asyncio.run(run())
