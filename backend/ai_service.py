import json
import logging
import os
import re
import uuid
import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

_API_KEY = os.getenv("CLOVA_STUDIO_API_KEY", "")
_MODEL = os.getenv("CLOVA_MODEL", "HCX-005")
_ENDPOINT = f"https://clovastudio.stream.ntruss.com/v3/chat-completions/{_MODEL}"

_PERSONA_SYSTEM = {
    "conservative": (
        "당신은 안정 지향 투자 전문가입니다. "
        "원금 보전과 꾸준한 수익을 최우선으로 합니다. "
        "베타가 낮고 시가총액이 큰 대형주, PER이 합리적인 종목을 선호합니다. "
        "투자자 성향보다 한 단계 더 안전하게 추천하세요."
    ),
    "aggressive": (
        "당신은 성장 지향 투자 전문가입니다. "
        "높은 성장 잠재력과 기술 혁신을 최우선으로 합니다. "
        "베타가 높더라도 빠른 성장, 강한 모멘텀, 시장 지배력이 있는 종목을 선호합니다. "
        "투자자 성향보다 한 단계 더 공격적으로 추천하세요."
    ),
}


def build_prompt(profile: dict, stocks: list[dict]) -> str:
    scores = profile["scores"]
    summary = profile["summary"]

    rows = []
    for s in stocks:
        per = f"{s['per']:.1f}" if s.get("per") is not None else "N/A"
        beta = f"{s['beta']:.2f}" if s.get("beta") is not None else "N/A"
        cap = f"${s['market_cap']/1e9:.0f}B" if s.get("market_cap") else "N/A"
        rows.append(
            f"- {s['ticker']} ({s['name']}): "
            f"현재가 ${s['current_price']:.2f} ({s['change_percent']:+.1f}%), "
            f"PER {per}, 베타 {beta}, 시총 {cap}, "
            f"52주 ${s['week_52_low']:.2f}~${s['week_52_high']:.2f}"
        )

    stock_table = "\n".join(rows)

    return f"""아래 투자자 프로필과 후보 종목 목록을 바탕으로 가장 적합한 5개 종목을 추천하고, 각 종목에 대해 이 투자자의 성향과 연결된 구체적인 추천 이유를 한국어로 작성해 주세요.

## 투자자 프로필
{summary}

점수 (10점 만점):
- 위험 허용도: {scores['risk_tolerance']}/10
- 투자 기간 선호: {scores['time_horizon']}/10
- 성장 선호도: {scores['growth_preference']}/10
- 투자 경험: {scores.get('experience_level', 'N/A')}/10

## 후보 종목 목록
{stock_table}

## 응답 형식 (JSON만 반환, 다른 텍스트 없음)
{{"recommendations": [{{"ticker": "TICKER", "reason": "2~3문장의 구체적 추천 이유"}}]}}

반드시 위 후보 목록에 있는 종목만 추천하세요. 정확히 5개를 추천하세요."""


def _parse_content(content: str) -> dict:
    """LLM 응답에서 JSON 추출. 코드펜스·앞뒤 설명 문장 방어적으로 제거."""
    text = content.strip()
    fence = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if fence:
        text = fence.group(1).strip()
    if not text.startswith("{"):
        start, end = text.find("{"), text.rfind("}")
        if start != -1 and end != -1 and end > start:
            text = text[start:end + 1]
    return json.loads(text)


async def get_recommendations(profile: dict, stocks: list[dict], persona: str) -> list[dict]:
    prompt = build_prompt(profile, stocks)
    system_prompt = _PERSONA_SYSTEM.get(persona, _PERSONA_SYSTEM["conservative"])

    headers = {
        "Authorization": f"Bearer {_API_KEY}",
        "X-NCP-CLOVASTUDIO-REQUEST-ID": str(uuid.uuid4()),
        "Content-Type": "application/json",
    }
    body = {
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user",   "content": prompt},
        ],
        "maxTokens": 1024,
        "temperature": 0.5,
        "topP": 0.8,
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.post(_ENDPOINT, headers=headers, json=body)
        except httpx.HTTPError as e:
            logger.error("Clova request failed: %r", e)
            raise RuntimeError("upstream_unavailable") from e

    if response.status_code != 200:
        logger.error("Clova API error %s: %s", response.status_code, response.text)
        raise RuntimeError("upstream_unavailable")

    try:
        content = response.json()["result"]["message"]["content"]
        data = _parse_content(content)
        return [
            {"ticker": str(r["ticker"]).strip().upper(), "reason": str(r["reason"])}
            for r in data["recommendations"]
        ]
    except (KeyError, TypeError, ValueError) as e:
        logger.error("Clova response parse error: %s", e)
        raise RuntimeError("upstream_bad_response")
