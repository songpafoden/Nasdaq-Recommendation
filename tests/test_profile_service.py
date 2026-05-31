import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.profile_service import calculate_scores, generate_profile_summary


def test_calculate_scores_minimum():
    answers = {
        "risk_loss": 1, "time_horizon": 1, "market_crash": 1,
        "return_expectation": 1, "investment_style": 1, "experience": 1,
    }
    scores = calculate_scores(answers)
    assert scores["risk_tolerance"] == 2.0
    assert scores["time_horizon"] == 2.0
    assert scores["growth_preference"] == 2.0


def test_calculate_scores_maximum():
    answers = {
        "risk_loss": 5, "time_horizon": 5, "market_crash": 5,
        "return_expectation": 5, "investment_style": 5, "experience": 5,
    }
    scores = calculate_scores(answers)
    assert scores["risk_tolerance"] == 10.0
    assert scores["time_horizon"] == 10.0
    assert scores["growth_preference"] == 10.0


def test_calculate_scores_midpoint():
    answers = {
        "risk_loss": 3, "time_horizon": 3, "market_crash": 3,
        "return_expectation": 3, "investment_style": 3, "experience": 3,
    }
    scores = calculate_scores(answers)
    assert scores["risk_tolerance"] == 6.0
    assert scores["time_horizon"] == 6.0
    assert scores["growth_preference"] == 6.0


def test_generate_profile_summary_contains_sectors():
    scores = {"risk_tolerance": 5.0, "time_horizon": 5.0, "growth_preference": 5.0}
    summary = generate_profile_summary(scores, ["Technology", "Healthcare"])
    assert "Technology" in summary
    assert "Healthcare" in summary


def test_generate_profile_summary_low_risk():
    scores = {"risk_tolerance": 2.0, "time_horizon": 2.0, "growth_preference": 2.0}
    summary = generate_profile_summary(scores, ["Consumer"])
    assert "민감" in summary or "보전" in summary
