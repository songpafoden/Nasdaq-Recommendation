# 나스닥 종목 추천

투자 성향 테스트를 기반으로 나스닥 종목 5개를 추천하는 웹앱.

## 준비물

- Python 3.11 이상
- 네이버 클라우드 플랫폼 계정 → CLOVA Studio 테스트 앱 생성 후 API 키 발급
  ([clovastudio.naver.com](https://clovastudio.naver.com))

## 설치 및 실행

```bash
# 의존성 설치
pip install -r requirements.txt

# 환경변수 설정
cp .env.example .env
# .env 파일을 열고 CLOVA_STUDIO_API_KEY, CLOVA_APIGW_API_KEY 에 실제 키 입력

# 서버 실행
uvicorn backend.main:app --reload --port 8000
```

브라우저에서 `http://localhost:8000` 접속

## 테스트 실행

```bash
pytest tests/ -v
```

## 주의사항

- 본 서비스는 투자 참고용이며, 법적 책임을 지지 않습니다.
- API 키는 절대 git에 커밋하지 마세요 (`.env` 는 `.gitignore` 에 포함됨).
- rate limiting: `/api/recommend` IP당 분당 3회 제한.
