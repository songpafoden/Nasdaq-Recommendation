# 📈 Nasdaq Recommendation

A web app that turns a 10-question investment test into stock ideas. HyperCLOVA X reads live financial data from Finnhub and suggests **five defensive and five aggressive Nasdaq stocks**, with a reason for each. The interface is in Korean.

<p align="center"><img src="images/screens.png" width="640" alt="Two app screens. Left: the first question of the investment test. Right: the investor profile with three scores, and a list of sample stocks"></p>

<p align="center"><sub>The stocks on the right are made-up samples. The profile and scores come from the real code.</sub></p>

## 🧩 How it fits together

<img src="images/how-it-fits.svg" width="100%" alt="The browser sends ten answers and sectors to the FastAPI server. The server scores the answers, picks up to 20 stocks from nasdaq_tickers.json, gets live numbers from Finnhub, asks HyperCLOVA X twice, and returns two lists">

## 🧮 How the score works

<img src="images/scores.svg" width="100%" alt="Ten example answers in four groups. They give risk tolerance 7.3, time horizon 8.0, growth preference 7.3 and experience 5.0">

The AI gets these four scores, a short summary of them, and the live numbers of every candidate stock. It then answers twice: once **one step safer** than your profile, and once **one step bolder**.

## ▶️ Run it

You need Python 3.11 or later and two API keys: [Clova Studio](https://clovastudio.ncloud.com) (test app key) and [Finnhub](https://finnhub.io) (free).

```bash
pip install -r requirements.txt
cp .env.example .env      # then put your two keys in .env
uvicorn backend.main:app --reload --port 8000
```

Open `http://localhost:8000`.

## ✏️ Use your own stock list

Edit the tickers in `backend/data/nasdaq_tickers.json`. Each sector is one list:

```json
"Cybersecurity": ["FTNT", "PANW", "CRWD", "ZS", "TENB"],
```

- Keep the **ten sector names** as they are. The page and the server both use them.
- Put the stocks you care about most **first**. Only 20 are checked per request, so the end of a long list may be left out.
- Keep at least five stocks per sector, or the two lists can come back short.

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
