# ExecSignal — Full Product Brief

## Idea

**Name:** ExecSignal  
**Tagline:** Track executive changes at target companies and auto-draft outreach the moment they happen  
**Created:** 2026-04-17  

### Target User
B2B sales reps and SDRs at SaaS companies with deal cycles over 60 days.

### Core Problem
Sales reps lose deals because a new CTO or CFO joins a target account and they find out weeks late — by which time a competitor has already booked the intro meeting. There is no lightweight tool that watches a curated watchlist of companies, detects leadership changes from SEC filings, and immediately drafts a personalized cold email contextualizing the change.

### Why Now
- A Show HN post tracking every US public company CEO/CFO change live from SEC filings hit 184 points in under 24 hours, validating strong demand.
- SEC EDGAR's full-text search API became freely accessible in 2024.
- OpenAI acquired personal finance startup Hiro, signaling AI is moving into proactive financial/corporate intelligence.
- Factory reached $1.5B valuation on enterprise AI tooling, showing B2B AI spend is peaking.

### Market Size Signal
Sales intelligence is a $3B+ market (ZoomInfo $1.5B ARR, Apollo.io $100M+ ARR). The HN post with 184 upvotes shows intense organic interest. No current tool combines real-time SEC/8-K executive change detection + auto-drafted outreach in a single lightweight web app.

---

## MVP Features

1. **Watchlist Manager** — user pastes a list of company tickers; app resolves them to SEC CIK identifiers and polls for new 8-K filings (Item 5.02: Director/Officer changes) every 6 hours.
2. **Change Feed** — a dashboard card per detected change showing the executive name, role, effective date, change type (appointed/departed), and a one-sentence AI summary of their appointment.
3. **One-Click Outreach Draft** — button per change that calls an LLM to generate a 3-sentence cold email acknowledging the leadership change, with optional sender name and product pitch personalization.

---

## Backend Plan (Final)

### Tech Stack
- Python FastAPI (async) + aiosqlite + SQLAlchemy async
- APScheduler with AsyncIOScheduler (MemoryJobStore)
- httpx (two clients: www.sec.gov + data.sec.gov)
- OpenAI AsyncClient (gpt-4o-mini)
- pydantic-settings for config

### Data Model
- `users`: id, email, created_at
- `api_keys`: id, user_id, key_hash (BLAKE2b), label, created_at, last_used_at
- `companies`: id, ticker, name, cik, created_at
- `watchlist_entries`: id, user_id, company_id, cik_status (pending/resolved/not_found), added_at
- `executive_changes`: id, company_id, executive_name, role, change_type, filing_date, accession_number, item_502_text, summary, created_at
- `outreach_drafts`: id, change_id (unique), sender_name, product_pitch, draft_body, created_at, updated_at

### API Endpoints
- `POST /api/v1/auth/register` — create user + API key
- `GET/POST/DELETE /api/v1/watchlist` — manage watchlist
- `GET /api/v1/changes` — paginated feed with draft_exists
- `POST/GET /api/v1/changes/{id}/draft` — generate/retrieve outreach draft
- `GET /api/v1/admin/stats` — admin stats

### Background Jobs
- `resolve_ciks` (every 5 min): fetches /files/company_tickers.json from SEC, resolves pending tickers to CIK
- `poll_sec_filings` (every 6 hr): per resolved company, fetches /submissions/CIK{cik}.json from data.sec.gov, filters 8-Ks, fetches primary document, scans for "Item 5.02", parses + inserts executive_changes

### Auth
- Bearer token in Authorization header
- BLAKE2b keyed hash (site SECRET_KEY) for storage
- HTTPBearer FastAPI dependency

---

## Frontend Plan (Final)

### Tech Stack
- React 18 + Vite + TailwindCSS v3
- react-router-dom v6
- No Redux — Context + useState + useEffect only

### Pages
- `/` — LandingPage: centered AuthCard with LoginForm (paste key) + RegisterForm (email → API key)
- `/dashboard` — change feed with FilterBar (All/Appointed/Departed), pagination (Load More)
- `/watchlist` — add/remove tickers, CIK resolution status badges, optimistic updates

### Key Patterns
- `ApiKeyContext`: localStorage-backed, XSS tradeoff documented in code
- `apiFetch`: injects Bearer header, handles 401 (clear key + redirect to /)
- `ChangeCard`: `draft_exists=true` → GET existing draft; `false` → show inputs → POST new draft
- Optimistic CRUD with try/catch rollback on watchlist mutations
- Client-side filter on `change_type` field (no extra fetch)
- Pagination: offset increments by 50 via Load More button

---

## Validator Corrections Applied

1. SEC EDGAR URLs fixed: `data.sec.gov` for submissions, `www.sec.gov` for documents; two separate httpx clients
2. CRITICAL: Primary document fetched + scanned for "Item 5.02" before inserting executive_changes row
3. SEC User-Agent header added to all EDGAR requests; 0.11s rate-limit sleep between calls
4. CORS middleware added to FastAPI (allow_origins from env var)
5. poll_log table removed (scope creep)
6. APScheduler MemoryJobStore (MVP) with documented restart behavior
7. AsyncOpenAI client used for async FastAPI handlers
8. Shared /changes response schema defined: { id, company_name, ticker, executive_name, role, change_type, filing_date, accession_number, summary, draft_exists }
9. Draft request body defined: { sender_name?, product_pitch? }
10. cik_status column added to watchlist_entries
11. BLAKE2b keyed hash (site secret) for API key storage
12. apiFetch 401 handler: clear localStorage + redirect to /
13. EmptyState with 6-hour polling message on dashboard
14. Optimistic rollback implemented in WatchlistPage
15. Pagination added to change feed (Load More button)
16. LandingPage includes register flow (POST /auth/register with email)
