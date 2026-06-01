import os
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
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

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

REQUIRED_QUESTIONS = {
    "risk_loss", "time_horizon", "market_crash",
    "return_expectation", "investment_style", "experience",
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
    stocks_data = get_stock_data(candidate_tickers)

    if not stocks_data:
        raise HTTPException(status_code=503, detail="주가 데이터를 가져올 수 없습니다.")

    profile = {"scores": scores, "summary": summary}
    recommendations = get_recommendations(profile, stocks_data)

    stocks_by_ticker = {s["ticker"]: s for s in stocks_data}
    result_stocks = []
    for rec in recommendations:
        stock = stocks_by_ticker.get(rec["ticker"])
        if stock:
            result_stocks.append(StockInfo(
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

    if len(result_stocks) < len(recommendations):
        logger.warning(
            "AI recommended %d tickers but only %d matched candidate pool",
            len(recommendations), len(result_stocks)
        )

    return RecommendResponse(
        profile_summary=summary,
        scores=scores,
        stocks=result_stocks,
    )


_FRONTEND = Path(__file__).parent.parent / "frontend"
if _FRONTEND.exists():
    app.mount("/", StaticFiles(directory=str(_FRONTEND), html=True), name="static")
