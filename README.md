# 📈 Nasdaq Recommendation

A web app that turns a 10-question investment test into stock ideas. HyperCLOVA X reads live financial data from Finnhub and suggests **five defensive and five aggressive Nasdaq stocks**, with a reason for each. The interface is in Korean.

## 🧭 How it works

1. Answer 10 questions about risk, time horizon, growth and experience.
2. Pick the sectors you like from 10 options.
3. Get two lists of five stocks, each with a short reason.

## ▶️ Run it

You need Python 3.11 or later and two API keys: [Clova Studio](https://clovastudio.ncloud.com) (test app key) and [Finnhub](https://finnhub.io) (free).

```bash
pip install -r requirements.txt
cp .env.example .env      # then put your two keys in .env
uvicorn backend.main:app --reload --port 8000
```

Open `http://localhost:8000`.

## 🧰 Built with

| Part | Choice |
|---|---|
| Backend | FastAPI |
| AI | HyperCLOVA X HCX-005 through the Clova Studio v3 API |
| Market data | Finnhub, fetched in parallel |
| Frontend | Plain JavaScript, using only `textContent` to prevent XSS |
| Tests | pytest with AsyncMock, run with `pytest tests/ -v` |

## 📌 Good to know

- It checks up to 20 stocks, spread evenly over your sectors. Each needs three calls, which fits Finnhub's free limit of 60 per minute.
- `/api/recommend` allows three requests per minute from one IP address.
- The stock list in `backend/data/nasdaq_tickers.json` was checked against Nasdaq listings on 15 December 2026. New or removed listings need a manual update.
- Never commit your API keys. `.env` is already in `.gitignore`.
- For reference only. This is not investment advice, and I take no legal responsibility for its use.
