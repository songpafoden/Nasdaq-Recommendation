import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
import asyncio
import logging
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

from backend.models import RecommendRequest, RecommendResponse, StockInfo
from backend.profile_service import calculate_scores, generate_profile_summary
from backend.stock_service import get_candidates, get_stock_data
from backend.ai_service import get_recommendations

load_dotenv()

limiter = Limiter(key_func=get_remote_address)
app = FastAPI(title="나스닥 종목 추천")
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

_ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=_ALLOWED_ORIGINS,
    allow_methods=["POST", "GET"],
    allow_headers=["Content-Type"],
)

REQUIRED_QUESTIONS = {
    "risk_loss", "time_horizon", "market_crash",
    "return_expectation", "investment_style", "experience",
    "volatility_comfort", "rebalancing", "dividend_preference", "knowledge",
}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/api/recommend", response_model=RecommendResponse)
@limiter.limit("3/minute")
async def recommend(request: Request, body: RecommendRequest):
    if not body.sectors:
        raise HTTPException(status_code=400, detail="섹터를 하나 이상 선택하세요.")

    answers = {a.question_id: a.answer_value for a in body.answers}
    if not REQUIRED_QUESTIONS.issubset(answers.keys()):
        raise HTTPException(status_code=400, detail="모든 질문에 답해야 합니다.")

    scores = calculate_scores(answers)
    summary = generate_profile_summary(scores, body.sectors)

    candidate_tickers = get_candidates(body.sectors)
    stocks_data = await get_stock_data(candidate_tickers)

    if not stocks_data:
        raise HTTPException(status_code=503, detail="주가 데이터를 가져올 수 없습니다.")

    profile = {"scores": scores, "summary": summary}
    try:
        con_recs, agg_recs = await asyncio.gather(
            get_recommendations(profile, stocks_data, "conservative"),
            get_recommendations(profile, stocks_data, "aggressive"),
        )
    except RuntimeError:
        raise HTTPException(status_code=503, detail="추천 생성에 실패했습니다. 잠시 후 다시 시도하세요.")

    stocks_by_ticker = {s["ticker"]: s for s in stocks_data}

    def _build_list(recs: list[dict]) -> list[StockInfo]:
        result = []
        seen = set()
        for rec in recs:
            stock = stocks_by_ticker.get(rec["ticker"])
            if stock and rec["ticker"] not in seen and len(result) < 5:
                seen.add(rec["ticker"])
                result.append(StockInfo(
                    ticker=stock["ticker"],
                    name=stock["name"],
                    current_price=stock["current_price"],
                    change_percent=stock["change_percent"],
                    per=stock.get("per"),
                    beta=stock.get("beta"),
                    market_cap=stock.get("market_cap"),
                    week_52_high=stock["week_52_high"],
                    week_52_low=stock["week_52_low"],
                    reason=rec["reason"],
                ))
        return result

    conservative_stocks = _build_list(con_recs)
    aggressive_stocks = _build_list(agg_recs)

    if not conservative_stocks and not aggressive_stocks:
        raise HTTPException(status_code=502, detail="추천 결과와 후보 종목이 일치하지 않습니다.")

    if len(conservative_stocks) < len(con_recs) or len(aggressive_stocks) < len(agg_recs):
        logger.warning(
            "Ticker mismatch — conservative %d/%d, aggressive %d/%d",
            len(conservative_stocks), len(con_recs),
            len(aggressive_stocks), len(agg_recs),
        )

    return RecommendResponse(
        profile_summary=summary,
        scores=scores,
        conservative=conservative_stocks,
        aggressive=aggressive_stocks,
    )


_FRONTEND = Path(__file__).parent.parent / "frontend"
if _FRONTEND.exists():
    app.mount("/", StaticFiles(directory=str(_FRONTEND), html=True), name="static")
