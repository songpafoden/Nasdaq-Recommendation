from pydantic import BaseModel, Field
from typing import Optional


class QuestionAnswer(BaseModel):
    question_id: str
    answer_value: int = Field(ge=1, le=5)


class RecommendRequest(BaseModel):
    answers: list[QuestionAnswer]
    sectors: list[str]


class StockInfo(BaseModel):
    ticker: str
    name: str
    current_price: float
    change_percent: float
    per: Optional[float] = None
    beta: Optional[float] = None
    market_cap: Optional[float] = None
    week_52_high: float
    week_52_low: float
    reason: str


class RecommendResponse(BaseModel):
    profile_summary: str
    scores: dict[str, float]
    stocks: list[StockInfo]
