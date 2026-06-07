import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.profile_service import calculate_scores, generate_profile_summary

ALL_MIN = {
    "risk_loss": 1, "time_horizon": 1, "market_crash": 1,
    "return_expectation": 1, "investment_style": 1, "experience": 1,
    "volatility_comfort": 1, "rebalancing": 1, "dividend_preference": 1, "knowledge": 1,
}
ALL_MAX = {k: 5 for k in ALL_MIN}
ALL_MID = {k: 3 for k in ALL_MIN}


def test_calculate_scores_minimum():
    scores = calculate_scores(ALL_MIN)
    assert scores["risk_tolerance"] == 2.0
    assert scores["time_horizon"] == 2.0
    assert scores["growth_preference"] == 2.0
    assert scores["experience_level"] == 2.0


def test_calculate_scores_maximum():
    scores = calculate_scores(ALL_MAX)
    assert scores["risk_tolerance"] == 10.0
    assert scores["time_horizon"] == 10.0
    assert scores["growth_preference"] == 10.0
    assert scores["experience_level"] == 10.0


def test_calculate_scores_midpoint():
    scores = calculate_scores(ALL_MID)
    assert scores["risk_tolerance"] == 6.0
    assert scores["time_horizon"] == 6.0
    assert scores["growth_preference"] == 6.0
    assert scores["experience_level"] == 6.0


def test_generate_profile_summary_contains_sectors():
    scores = {"risk_tolerance": 5.0, "time_horizon": 5.0, "growth_preference": 5.0}
    summary = generate_profile_summary(scores, ["AI_Semiconductors", "Fintech"])
    assert "AI·반도체" in summary
    assert "핀테크" in summary


def test_generate_profile_summary_low_risk():
    scores = {"risk_tolerance": 2.0, "time_horizon": 2.0, "growth_preference": 2.0}
    summary = generate_profile_summary(scores, ["Ecommerce_Consumer"])
    assert "민감" in summary or "보전" in summary
