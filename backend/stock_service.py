import asyncio
import json
import logging
import os
import time
from itertools import zip_longest
from pathlib import Path
import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)
_DATA_PATH = Path(__file__).parent / "data" / "nasdaq_tickers.json"

_FINNHUB_KEY = os.getenv("FINNHUB_API_KEY", "")
_BASE = "https://finnhub.io/api/v1"

_CACHE: dict[str, tuple[float, dict]] = {}
_CACHE_TTL = 600
_TARGET = 20  # 종목당 3회 호출 — Finnhub 무료 한도(분당 60회)에 맞춤
_CONCURRENCY = 20


def get_candidates(sectors: list[str]) -> list[str]:
    with open(_DATA_PATH, encoding="utf-8") as f:
        all_tickers: dict[str, list[str]] = json.load(f)
    # 후보는 이후 _TARGET개로 잘리므로, 선택한 섹터가 고르게 남도록 번갈아 담는다
    groups = [all_tickers.get(sector, []) for sector in sectors]
    interleaved = [t for row in zip_longest(*groups) for t in row if t]
    return list(dict.fromkeys(interleaved))


async def _fetch_one(client: httpx.AsyncClient, ticker: str) -> dict:
    headers = {"X-Finnhub-Token": _FINNHUB_KEY}
    quote_r, profile_r, metric_r = await asyncio.gather(
        client.get(f"{_BASE}/quote?symbol={ticker}", headers=headers),
        client.get(f"{_BASE}/stock/profile2?symbol={ticker}", headers=headers),
        client.get(f"{_BASE}/stock/metric?symbol={ticker}&metric=all", headers=headers),
    )
    for r in (quote_r, profile_r, metric_r):
        r.raise_for_status()
    quote = quote_r.json()
    if not quote.get("c"):
        raise ValueError("현재가 없음")  # 상장폐지 등 — 0달러 종목으로 추천되는 것을 방지
    profile = profile_r.json()
    metric = metric_r.json().get("metric", {})
    cap_millions = profile.get("marketCapitalization") or 0
    return {
        "ticker": ticker,
        "name": profile.get("name", ticker),
        "current_price": float(quote.get("c") or 0.0),
        "change_percent": float(quote.get("dp") or 0.0),
        "per": metric.get("peBasicExclExtraTTM"),
        "beta": metric.get("beta"),
        "market_cap": cap_millions * 1e6 if cap_millions else None,
        "week_52_high": float(metric.get("52WeekHigh") or 0.0),
        "week_52_low": float(metric.get("52WeekLow") or 0.0),
    }


async def get_stock_data(tickers: list[str]) -> list[dict]:
    now = time.time()
    cached: list[dict] = []
    to_fetch: list[str] = []

    for ticker in tickers:
        entry = _CACHE.get(ticker)
        if entry and entry[0] > now:
            cached.append(entry[1])
        else:
            to_fetch.append(ticker)

    to_fetch = to_fetch[:max(0, _TARGET - len(cached))]

    if not to_fetch:
        return cached[:_TARGET]

    sem = asyncio.Semaphore(_CONCURRENCY)

    async def _safe_fetch(ticker: str, client: httpx.AsyncClient) -> dict | None:
        async with sem:
            try:
                data = await _fetch_one(client, ticker)
                _CACHE[ticker] = (time.time() + _CACHE_TTL, data)
                return data
            except Exception as e:
                logger.warning("종목 %s 조회 실패: %s", ticker, e)
                return None

    async with httpx.AsyncClient(timeout=10.0) as client:
        results = await asyncio.gather(*[_safe_fetch(t, client) for t in to_fetch])

    fresh = [r for r in results if r is not None]
    return (cached + fresh)[:_TARGET]
