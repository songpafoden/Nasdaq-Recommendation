def calculate_scores(answers: dict[str, int]) -> dict[str, float]:
    risk_tolerance = (answers["risk_loss"] + answers["market_crash"]) / 2 * 2
    time_horizon = answers["time_horizon"] * 2
    growth_preference = (answers["return_expectation"] + answers["investment_style"]) / 2 * 2
    experience_level = answers["experience"] * 2

    return {
        "risk_tolerance": round(risk_tolerance, 1),
        "time_horizon": round(time_horizon, 1),
        "growth_preference": round(growth_preference, 1),
        "experience_level": round(experience_level, 1),
    }


def generate_profile_summary(scores: dict[str, float], sectors: list[str]) -> str:
    risk = scores["risk_tolerance"]
    time = scores["time_horizon"]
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

    sector_text = ", ".join(sectors) if sectors else "전 섹터"

    exp = scores.get("experience_level", 6.0)
    if exp <= 4:
        exp_desc = "투자 경험이 적은 편이다"
    else:
        exp_desc = "투자 경험이 있는 편이다"

    return (
        f"이 투자자는 {risk_desc}. "
        f"{time_desc}. "
        f"{growth_desc}. "
        f"{exp_desc}. "
        f"관심 섹터는 {sector_text}이다."
    )
