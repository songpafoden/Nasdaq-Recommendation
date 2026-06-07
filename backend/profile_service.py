_SECTOR_LABELS: dict[str, str] = {
    "AI_Semiconductors":   "AI·반도체",
    "Cloud_SaaS":          "클라우드·SaaS",
    "Cybersecurity":       "사이버보안",
    "Biotech":             "바이오테크",
    "Medical_Devices":     "의료기기·헬스",
    "Ecommerce_Consumer":  "이커머스·소비",
    "Fintech":             "핀테크",
    "Social_Media":        "소셜미디어·광고",
    "Media_Entertainment": "미디어·엔터",
    "EV_Mobility":         "EV·모빌리티",
}


def calculate_scores(answers: dict[str, int]) -> dict[str, float]:
    risk_tolerance = (
        answers["risk_loss"] + answers["market_crash"] + answers["volatility_comfort"]
    ) / 3 * 2
    time_horizon = (answers["time_horizon"] + answers["rebalancing"]) / 2 * 2
    growth_preference = (
        answers["return_expectation"] + answers["investment_style"] + answers["dividend_preference"]
    ) / 3 * 2
    experience_level = (answers["experience"] + answers["knowledge"]) / 2 * 2

    return {
        "risk_tolerance":   round(risk_tolerance, 1),
        "time_horizon":     round(time_horizon, 1),
        "growth_preference": round(growth_preference, 1),
        "experience_level": round(experience_level, 1),
    }


def generate_profile_summary(scores: dict[str, float], sectors: list[str]) -> str:
    risk   = scores["risk_tolerance"]
    time   = scores["time_horizon"]
    growth = scores["growth_preference"]

    if risk <= 3:
        risk_desc = "손실에 매우 민감하며 원금 보전을 최우선으로 한다"
    elif risk <= 6:
        risk_desc = "적정 수준의 리스크를 감수할 수 있다"
    else:
        risk_desc = "높은 변동성과 리스크를 기꺼이 수용한다"

    if time <= 4:
        time_desc = "단기(1년 이하) 투자를 선호한다"
    elif time <= 7:
        time_desc = "중기(1~3년) 보유를 선호한다"
    else:
        time_desc = "장기(3년 이상) 투자를 선호한다"

    if growth <= 3:
        growth_desc = "안정적인 배당과 가치주를 선호한다"
    elif growth <= 6:
        growth_desc = "성장성과 안정성의 균형을 원한다"
    else:
        growth_desc = "높은 성장 가능성을 가진 종목을 선호한다"

    exp = scores.get("experience_level", 6.0)
    if exp <= 4:
        exp_desc = "투자 경험이 적은 편이다"
    else:
        exp_desc = "투자 경험이 있는 편이다"

    labels = [_SECTOR_LABELS.get(s, s) for s in sectors]
    sector_text = ", ".join(labels) if labels else "전 섹터"

    return (
        f"이 투자자는 {risk_desc}. "
        f"{time_desc}. "
        f"{growth_desc}. "
        f"{exp_desc}. "
        f"관심 섹터는 {sector_text}이다."
    )
