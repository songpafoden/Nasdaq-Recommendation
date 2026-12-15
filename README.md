# 종목핏 — 나스닥 종목 추천

10문항 투자 성향 테스트와 관심 섹터를 입력하면, HyperCLOVA X가 Finnhub 실시간 재무지표를 참고해 나스닥 종목을 **보수·공격 두 전략으로 각 5개씩** 추천하는 웹앱.

## 준비물

- Python 3.11 이상
- **Clova Studio** 테스트 앱 API 키 — [clovastudio.naver.com](https://clovastudio.naver.com) 에서 발급
- **Finnhub** API 키 — [finnhub.io](https://finnhub.io) 에서 무료 발급

## 설치 및 실행

```bash
# 의존성 설치
pip install -r requirements.txt

# 환경변수 설정
cp .env.example .env
# .env 파일을 열고 아래 두 키 입력
#   CLOVA_STUDIO_API_KEY=<Clova Studio 테스트 앱 키>
#   FINNHUB_API_KEY=<Finnhub API 키>

# 서버 실행
uvicorn backend.main:app --reload --port 8000
```

브라우저에서 `http://localhost:8000` 접속

## 사용 흐름

1. **10문항** 투자 성향 테스트 응답 (위험 허용도·투자 기간·성장 선호도·경험)
2. **10개 섹터** 중 관심 섹터 복수 선택
3. **추천 받기** 클릭 → 보수·공격 두 탭으로 각 5종목 + 한국어 추천 이유 확인

## 테스트 실행

```bash
pytest tests/ -v
```

## 주요 기술 스택

| 구성 | 내용 |
|------|------|
| 백엔드 | FastAPI (Python) |
| AI | HyperCLOVA X HCX-005 (Clova Studio v3 API) |
| 주가 데이터 | Finnhub API (실시간, 병렬 조회) |
| 프론트엔드 | Vanilla JS (XSS 방지: textContent 전용) |
| 테스트 | pytest / AsyncMock |

## 주의사항

- 선택한 섹터에서 고르게 최대 20개 종목만 조회합니다. 종목당 3회 호출하므로 Finnhub 무료 한도(분당 60회)에 맞춘 값입니다.
- 후보 종목 목록(`backend/data/nasdaq_tickers.json`)은 2026년 12월 15일 나스닥 상장 목록과 대조했습니다. 상장 이전이나 폐지가 생기면 직접 갱신해야 합니다.
- 본 서비스는 투자 참고용이며, 법적 책임을 지지 않습니다.
- API 키는 절대 git에 커밋하지 마세요 (`.env`는 `.gitignore`에 포함됨).
- `/api/recommend` IP당 분당 3회 rate limit 적용.
