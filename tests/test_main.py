import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock

VALID_BODY = {
    "answers": [
        {"question_id": "risk_loss",           "answer_value": 3},
        {"question_id": "time_horizon",         "answer_value": 3},
        {"question_id": "market_crash",         "answer_value": 3},
        {"question_id": "return_expectation",   "answer_value": 3},
        {"question_id": "investment_style",     "answer_value": 3},
        {"question_id": "experience",           "answer_value": 3},
        {"question_id": "volatility_comfort",   "answer_value": 3},
        {"question_id": "rebalancing",          "answer_value": 3},
        {"question_id": "dividend_preference",  "answer_value": 3},
        {"question_id": "knowledge",            "answer_value": 3},
    ],
    "sectors": ["AI_Semiconductors"],
}

MOCK_STOCKS = [
    {
        "ticker": t, "name": f"{t} Inc.", "current_price": 100.0,
        "change_percent": 1.0, "per": 20.0, "beta": 1.0,
        "market_cap": 1_000_000_000, "week_52_high": 120.0, "week_52_low": 80.0,
    }
    for t in ["AAPL", "MSFT", "NVDA", "AMD", "NET"]
]

MOCK_RECS = [
    {"ticker": "AAPL", "reason": "안정적 성장주"},
    {"ticker": "MSFT", "reason": "클라우드"},
    {"ticker": "NVDA", "reason": "AI"},
    {"ticker": "AMD",  "reason": "반도체"},
    {"ticker": "NET",  "reason": "보안"},
]


def test_health_check():
    from backend.main import app
    client = TestClient(app)
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_recommend_empty_sectors_returns_400():
    from backend.main import app
    client = TestClient(app)
    body = {**VALID_BODY, "sectors": []}
    response = client.post("/api/recommend", json=body)
    assert response.status_code == 400


def test_recommend_missing_question_returns_400():
    from backend.main import app
    client = TestClient(app)
    body = {**VALID_BODY, "answers": VALID_BODY["answers"][:5]}
    response = client.post("/api/recommend", json=body)
    assert response.status_code == 400


def test_recommend_success():
    from backend.main import app
    client = TestClient(app)
    with patch("backend.main.get_stock_data", new=AsyncMock(return_value=MOCK_STOCKS)), \
         patch("backend.main.get_recommendations", new=AsyncMock(return_value=MOCK_RECS)):
        response = client.post("/api/recommend", json=VALID_BODY)
    assert response.status_code == 200
    data = response.json()
    assert "profile_summary" in data
    assert "scores" in data
    assert "conservative" in data
    assert "aggressive" in data
    assert len(data["conservative"]) == 5
    assert data["conservative"][0]["ticker"] == "AAPL"


def test_recommend_drops_duplicate_tickers():
    from backend.main import app, limiter
    limiter.reset()
    client = TestClient(app)
    with patch("backend.main.get_stock_data", new=AsyncMock(return_value=MOCK_STOCKS)), \
         patch("backend.main.get_recommendations", new=AsyncMock(return_value=MOCK_RECS[:2] + MOCK_RECS[:2])):
        response = client.post("/api/recommend", json=VALID_BODY)
    assert [s["ticker"] for s in response.json()["conservative"]] == ["AAPL", "MSFT"]
