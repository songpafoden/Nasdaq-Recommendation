from pydantic import BaseModel, Field
from typing import Optional, Literal

Sector = Literal[
    "AI_Semiconductors", "Cloud_SaaS", "Cybersecurity",
    "Biotech", "Medical_Devices",
    "Ecommerce_Consumer", "Fintech",
    "Social_Media", "Media_Entertainment", "EV_Mobility",
]


class QuestionAnswer(BaseModel):
    question_id: str
    answer_value: int = Field(ge=1, le=5)


class RecommendRequest(BaseModel):
    answers: list[QuestionAnswer] = Field(max_length=20)
    sectors: list[Sector] = Field(max_length=10)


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
    conservative: list[StockInfo]
    aggressive: list[StockInfo]
