import json
from pathlib import Path
import yfinance as yf

_DATA_PATH = Path(__file__).parent / "data" / "nasdaq_tickers.json"


def get_candidates(sectors: list[str]) -> list[str]:
    with open(_DATA_PATH, encoding="utf-8") as f:
        all_tickers: dict[str, list[str]] = json.load(f)
    candidates: set[str] = set()
    for sector in sectors:
        candidates.update(all_tickers.get(sector, []))
    return list(candidates)


def get_stock_data(tickers: list[str]) -> list[dict]:
    result = []
    for ticker in tickers:
        try:
            info = yf.Ticker(ticker).info
            current_price = info.get("currentPrice") or info.get("regularMarketPrice") or 0.0
            result.append({
                "ticker": ticker,
                "name": info.get("longName", ticker),
                "current_price": float(current_price),
                "change_percent": float(info.get("regularMarketChangePercent") or 0.0),
                "per": info.get("trailingPE"),
                "beta": info.get("beta"),
                "market_cap": info.get("marketCap"),
                "week_52_high": float(info.get("fiftyTwoWeekHigh") or 0.0),
                "week_52_low": float(info.get("fiftyTwoWeekLow") or 0.0),
            })
        except Exception:
            continue
    return result
