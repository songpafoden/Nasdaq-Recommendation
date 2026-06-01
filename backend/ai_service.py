import json
import os
import uuid
import httpx
from dotenv import load_dotenv

load_dotenv()

_API_KEY = os.getenv("CLOVA_STUDIO_API_KEY", "")
_APIGW_KEY = os.getenv("CLOVA_APIGW_API_KEY", "")
_ENDPOINT = "https://clovastudio.stream.naver.com/testapp/v1/chat-completions/HCX-003"


def build_prompt(profile: dict, stocks: list[dict]) -> str:
    scores = profile["scores"]
    summary = profile["summary"]

    rows = []
    for s in stocks:
        per = f"{s['per']:.1f}" if s.get("per") else "N/A"
        beta = f"{s['beta']:.2f}" if s.get("beta") else "N/A"
        cap = f"${s['market_cap']/1e9:.0f}B" if s.get("market_cap") else "N/A"
        rows.append(
            f"- {s['ticker']} ({s['name']}): "
            f"현재가 ${s['current_price']:.2f} ({s['change_percent']:+.1f}%), "
            f"PER {per}, 베타 {beta}, 시총 {cap}, "
            f"52주 ${s['week_52_low']:.2f}~${s['week_52_high']:.2f}"
        )

    stock_table = "\n".join(rows)

    return f"""당신은 투자 성향 분석 전문가입니다. 아래 투자자 프로필과 후보 종목 목록을 바탕으로 가장 적합한 5개 종목을 추천하고, 각 종목에 대해 이 투자자의 성향과 연결된 구체적인 추천 이유를 한국어로 작성해 주세요.

## 투자자 프로필
{summary}

점수 (10점 만점):
- 위험 허용도: {scores['risk_tolerance']}/10
- 투자 기간 선호: {scores['time_horizon']}/10
- 성장 선호도: {scores['growth_preference']}/10

## 후보 종목 목록
{stock_table}

## 응답 형식 (JSON만 반환, 다른 텍스트 없음)
{{"recommendations": [{{"ticker": "TICKER", "reason": "2~3문장의 구체적 추천 이유"}}]}}

반드시 위 후보 목록에 있는 종목만 추천하세요. 정확히 5개를 추천하세요."""


def get_recommendations(profile: dict, stocks: list[dict]) -> list[dict]:
    prompt = build_prompt(profile, stocks)

    headers = {
        "X-NCP-CLOVASTUDIO-API-KEY": _API_KEY,
        "X-NCP-APIGW-API-KEY": _APIGW_KEY,
        "X-NCP-CLOVASTUDIO-REQUEST-ID": str(uuid.uuid4()),
        "Content-Type": "application/json",
    }
    body = {
        "messages": [{"role": "user", "content": prompt}],
        "maxTokens": 1024,
        "temperature": 0.5,
        "topP": 0.8,
    }

    response = httpx.post(_ENDPOINT, headers=headers, json=body, timeout=30.0)

    if response.status_code != 200:
        raise RuntimeError(f"Clova Studio API 오류: {response.status_code} {response.text}")

    content = response.json()["result"]["message"]["content"]
    data = json.loads(content)
    return data["recommendations"]
