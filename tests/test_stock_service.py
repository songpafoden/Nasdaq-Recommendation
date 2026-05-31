import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from unittest.mock import patch, MagicMock
from backend.stock_service import get_candidates, get_stock_data


def test_get_candidates_technology():
    candidates = get_candidates(["Technology"])
    assert len(candidates) > 0
    assert "AAPL" in candidates


def test_get_candidates_deduplicates():
    candidates = get_candidates(["Technology", "Technology"])
    assert len(candidates) == len(set(candidates))


def test_get_candidates_multiple_sectors():
    tech = get_candidates(["Technology"])
    health = get_candidates(["Healthcare"])
    both = get_candidates(["Technology", "Healthcare"])
    assert len(both) <= len(tech) + len(health)


def test_get_stock_data_handles_exception():
    with patch("backend.stock_service.yf.Ticker") as mock_ticker:
        mock_ticker.side_effect = Exception("Network error")
        result = get_stock_data(["AAPL"])
        assert result == []


def test_get_stock_data_returns_list():
    mock_info = {
        "longName": "Apple Inc.",
        "currentPrice": 150.0,
        "regularMarketChangePercent": 1.5,
        "trailingPE": 25.0,
        "beta": 1.2,
        "marketCap": 2_000_000_000_000,
        "fiftyTwoWeekHigh": 180.0,
        "fiftyTwoWeekLow": 120.0,
    }
    with patch("backend.stock_service.yf.Ticker") as mock_ticker:
        instance = MagicMock()
        instance.info = mock_info
        mock_ticker.return_value = instance
        result = get_stock_data(["AAPL"])
        assert len(result) == 1
        assert result[0]["ticker"] == "AAPL"
        assert result[0]["current_price"] == 150.0
