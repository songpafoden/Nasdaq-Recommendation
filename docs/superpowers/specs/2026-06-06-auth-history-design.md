# 설계 문서: 게스트 / 로그인 이중 접근 모드 + 추천 기록 저장

**날짜:** 2026-06-06  
**상태:** 승인됨

---

## 개요

현재 완전 무상태(stateless)인 앱에 이메일+비밀번호 인증과 SQLite 기반 추천 기록 저장 기능을 추가한다.  
첫 화면에서 게스트/로그인 중 하나를 선택하고, 로그인 사용자는 추천 결과가 자동 저장된다.

---

## 아키텍처

### 새로 추가되는 파일

| 파일 | 역할 |
|------|------|
| `backend/db.py` | SQLite 연결, 테이블 초기화, 사용자·기록 CRUD |
| `backend/auth_service.py` | bcrypt 비밀번호 해시·검증, JWT 발급·검증 |

### 수정되는 파일

| 파일 | 변경 내용 |
|------|-----------|
| `backend/models.py` | `UserCreate`, `UserLogin`, `Token`, `HistoryItem`, `HistoryListItem` 모델 추가 |
| `backend/main.py` | auth/history 엔드포인트 추가, `/api/recommend`에 선택적 저장 로직 추가 |
| `frontend/index.html` | 랜딩 페이지(게스트/로그인 선택), 로그인·회원가입 폼, 내 기록 페이지 섹션 추가 |
| `frontend/app.js` | 로그인 상태 관리(localStorage JWT), 화면 전환 로직, 기록 목록·상세 렌더링 |
| `requirements.txt` | `PyJWT`, `passlib[bcrypt]` 추가 |

---

## DB 스키마

```sql
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    email         TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS history (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sectors         TEXT NOT NULL,  -- JSON array e.g. ["Technology","Fintech"]
    answers         TEXT NOT NULL,  -- JSON array of {question_id, answer_value}
    scores          TEXT NOT NULL,  -- JSON object {risk_tolerance, time_horizon, growth_preference, experience_level}
    profile_summary TEXT NOT NULL,
    stocks          TEXT NOT NULL   -- JSON array of StockInfo objects
);
```

**20개 초과 처리:** `history` 행 삽입 직후, 해당 `user_id`의 레코드가 20개를 초과하면 `created_at` 기준 가장 오래된 것부터 삭제한다.

---

## API 엔드포인트

### 인증

| 메서드 | 경로 | 요청 바디 | 응답 |
|--------|------|-----------|------|
| `POST` | `/api/auth/register` | `{email, password}` | `{access_token, token_type}` |
| `POST` | `/api/auth/login` | `{email, password}` | `{access_token, token_type}` |

- 비밀번호: 최소 8자 이상 검증
- 이메일 중복 시 `409 Conflict`
- 인증 실패 시 `401 Unauthorized`
- JWT 만료 시간: 7일

### 기록

| 메서드 | 경로 | 인증 | 응답 |
|--------|------|------|------|
| `GET` | `/api/history` | Bearer JWT 필수 | 최근 20개 목록 (날짜·섹터·종목 티커만) |
| `GET` | `/api/history/{id}` | Bearer JWT 필수 | 해당 기록 전체 상세 |

### 기존 엔드포인트 변경

`POST /api/recommend`:
- `Authorization: Bearer <token>` 헤더가 있고 유효하면 결과를 `history` 테이블에 저장 후 응답에 `history_id` 필드 추가
- 헤더가 없거나 유효하지 않으면 기존과 동일하게 동작 (게스트, 저장 안 함)

---

## 프론트엔드 화면 흐름

### 게스트 흐름

```
랜딩 (게스트로 시작 선택)
  → 테스트 폼 (기존 화면)
  → 결과 화면 + 하단 저장 유도 배너 ("저장하려면 로그인")
```

### 로그인 사용자 흐름

```
랜딩 (로그인 선택)
  → 로그인 폼 (없으면 회원가입 링크)
  → 테스트 폼 (상단 우측: "내 기록" 링크 + "로그아웃")
  → 결과 화면 + "기록이 저장되었습니다" 확인 메시지
  → (선택) 내 기록 페이지: 날짜·섹터·종목 카드 목록 (최근 20개)
```

### 상태 관리

- JWT는 `localStorage`에 `nasdaq_token` 키로 저장
- 페이지 로드 시 토큰 존재 여부로 로그인 상태 판단
- 토큰 만료(7일) 시 401 응답 수신 → 자동 로그아웃 후 랜딩으로 이동

---

## 보안 고려사항

- 비밀번호: `passlib[bcrypt]` 해시 저장, 평문 절대 미저장
- JWT: `SECRET_KEY` 환경변수로 서명 (`.env`에 추가, `.env.example`에도 키 이름 추가)
- 타인의 기록 접근 방지: `/api/history/{id}` 에서 `user_id` 일치 여부 검증 후 불일치 시 `403`
- 동적 데이터(이메일 등) 렌더링은 기존 방침대로 `textContent`만 사용

---

## 에러 처리

| 상황 | HTTP 상태 |
|------|-----------|
| 이메일 중복 회원가입 | 409 |
| 이메일·비밀번호 불일치 | 401 |
| JWT 없음 / 만료 / 위조 | 401 |
| 타인 기록 접근 | 403 |
| 존재하지 않는 기록 ID | 404 |

---

## 테스트 계획

- `test_auth.py` 신규: 회원가입·로그인·중복·토큰 검증 케이스
- `test_history.py` 신규: 기록 저장·조회·20개 초과 삭제·타인 접근 차단 케이스
- `test_main.py` 수정: `/api/recommend`에 JWT 헤더 유무 두 케이스 추가

---

## 범위 외 (이번 구현에서 제외)

- 비밀번호 재설정 (이메일 발송)
- 소셜 로그인 (Google / Kakao OAuth)
- 회원 탈퇴
- 기록 수동 삭제
