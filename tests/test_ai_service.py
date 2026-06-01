import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from unittest.mock import patch, MagicMock
from backend.ai_service import build_prompt, get_recommendations

SAMPLE_PROFILE = {
    "scores": {"risk_tolerance": 5.0, "time_horizon": 6.0, "growth_preference": 7.0},
    "summary": "이 투자자는 적정 수준의 리스크를 감수할 수 있다.",
}

SAMPLE_STOCKS = [
    {
        "ticker": "AAPL", "name": "Apple Inc.", "current_price": 150.0,
        "change_percent": 1.5, "per": 25.0, "beta": 1.2,
        "market_cap": 2_000_000_000_000, "week_52_high": 180.0, "week_52_low": 120.0,
    }
]

MOCK_CLOVA_RESPONSE = {
    "status": {"code": "20000", "message": "OK"},
    "result": {
        "message": {
            "role": "assistant",
            "content": json.dumps({
                "recommendations": [
                    {"ticker": "AAPL", "reason": "안정적 성장주"},
                    {"ticker": "MSFT", "reason": "클라우드 강자"},
                    {"ticker": "NVDA", "reason": "AI 반도체 선두"},
                    {"ticker": "AMGN", "reason": "바이오 안정주"},
                    {"ticker": "COST", "reason": "소비재 우량주"},
                ]
            })
        }
    }
}


def test_build_prompt_contains_profile_summary():
    prompt = build_prompt(SAMPLE_PROFILE, SAMPLE_STOCKS)
    assert "적정 수준의 리스크" in prompt


def test_build_prompt_contains_ticker():
    prompt = build_prompt(SAMPLE_PROFILE, SAMPLE_STOCKS)
    assert "AAPL" in prompt


def test_get_recommendations_returns_list():
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = MOCK_CLOVA_RESPONSE

    with patch("backend.ai_service.httpx.post", return_value=mock_resp):
        result = get_recommendations(SAMPLE_PROFILE, SAMPLE_STOCKS)
        assert len(result) == 5
        assert result[0]["ticker"] == "AAPL"
        assert "reason" in result[0]


def test_get_recommendations_raises_on_api_error():
    mock_resp = MagicMock()
    mock_resp.status_code = 401
    mock_resp.text = "Unauthorized"

    with patch("backend.ai_service.httpx.post", return_value=mock_resp):
        try:
            get_recommendations(SAMPLE_PROFILE, SAMPLE_STOCKS)
            assert False, "예외가 발생해야 함"
        except RuntimeError as e:
            assert "401" in str(e)
