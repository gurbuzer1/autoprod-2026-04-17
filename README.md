# ExecSignal

> Track executive changes at target companies and auto-draft outreach the moment they happen.

**Created:** 2026-04-17 (auto-generated MVP)

---

## What It Does

ExecSignal monitors SEC 8-K filings (Item 5.02 — Director/Officer Changes) for a curated watchlist of public companies. When a new CTO, CFO, CEO, or other executive is appointed or departs, ExecSignal surfaces the change in a live feed and lets B2B sales reps generate a personalized cold outreach email with one click.

**Target user:** B2B sales reps and SDRs at SaaS companies with deal cycles over 60 days.

**Core problem:** Sales reps lose deals because a new CTO or CFO joins a target account and they find out weeks late — by which time a competitor has already booked the intro meeting.

---

## Features

1. **Watchlist Manager** — Add companies by ticker. ExecSignal resolves SEC CIK identifiers automatically and polls for new 8-K filings every 6 hours.
2. **Change Feed** — Real-time dashboard of detected executive changes: name, role, change type (appointed/departed), effective date, and an AI-generated summary.
3. **One-Click Outreach Draft** — Generate a 3-sentence personalized cold email referencing the leadership change. Optionally provide your name and product pitch for extra personalization.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18 + Vite + TailwindCSS v3 |
| Backend | Python FastAPI (async) |
| Database | SQLite via SQLAlchemy (aiosqlite) |
| Scheduler | APScheduler (AsyncIOScheduler) |
| Data source | SEC EDGAR free API (no key required) |
| LLM | OpenAI gpt-4o-mini (AsyncOpenAI) |

---

## Project Structure

```
execsignal-backend/   # FastAPI API + background jobs
execsignal-frontend/  # React + Vite web app
```

---

## How to Run

### Backend

```bash
cd execsignal-backend

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env — set SECRET_KEY, SEC_USER_AGENT, OPENAI_API_KEY, ADMIN_SECRET

# Start server
bash run.sh
# → http://localhost:8000
```

### Frontend

```bash
cd execsignal-frontend

# Install dependencies
npm install

# Start dev server
npm run dev
# → http://localhost:5173
```

### First-time Setup

1. Register a user and get an API key:
   ```bash
   curl -X POST http://localhost:8000/api/v1/auth/register \
     -H "Content-Type: application/json" \
     -d '{"email": "you@company.com"}'
   # Returns: { "api_key": "...", "user_id": 1, "email": "..." }
   ```
2. Open `http://localhost:5173`, paste the API key, click **Enter Dashboard**.
3. Go to **Watchlist**, add company tickers (e.g., `AAPL`, `CRM`, `MSFT`).
4. CIK resolution runs within 5 minutes. Filing polls run every 6 hours (or trigger via admin endpoint).

---

## Why Now

- A Show HN post tracking US public company CEO/CFO changes live from SEC filings hit 184 points in under 24 hours — validating strong demand.
- SEC EDGAR's full-text search API became freely accessible in 2024, making the data pipeline trivial.
- Sales intelligence is a $3B+ market. ZoomInfo charges $15k+/yr and buries executive change alerts. This is a lightweight, focused alternative.

---

## Known MVP Limitations

- APScheduler uses MemoryJobStore — jobs reset on restart. Re-add is safe (jobs have `replace_existing=True`).
- `submissions.json` returns only the ~40 most recent filings per company. Pagination deferred.
- Item 5.02 parsing uses regex heuristics. Human review recommended before sending outreach.
- API keys are stored in browser localStorage (acceptable for MVP internal tool; document XSS tradeoff noted in code).
