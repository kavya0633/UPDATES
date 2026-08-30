# UPDATES — Real Time. Verified.

Multi-platform social intelligence and public-conversation analytics for the Indian context.
Built for **Smart India Hackathon 2026**.

> **Status: Phase 1 of 12.** This delivers a fully runnable skeleton: Docker, PostgreSQL,
> Redis, FastAPI, Next.js, mock data generation, and a working dashboard driven entirely
> by real API calls (no hard-coded analytics in the frontend). Later phases (ML models,
> BERTopic, network analysis, live platform adapters, replay engine, AI insight via a real
> LLM, propagation/anomaly detection) build on top of this foundation without breaking the
> API contracts defined here.

---

## 1. Project Overview

UPDATES monitors public conversations across X, Reddit, YouTube, Telegram, Instagram, and
Facebook, and surfaces:

- trending/emerging topics, sentiment, and language distribution
- "what's driving the conversation" (topic drivers)
- representative public voices (real, non-fabricated, anonymized)
- data confidence / quality scoring
- (later phases) network topology, influencer detection, cross-platform propagation, and
  coordination/anomaly detection

The system **never fabricates** individual demographic data, quotes, or statistics. Where a
signal is unavailable, the UI says so explicitly instead of guessing.

## 2. Architecture

```
React/Next.js (frontend)
        │  fetch() — typed API client (src/services/api.ts)
        ▼
FastAPI (backend/app)
        │
        ├── api/routes/      → HTTP + WebSocket endpoints (/api/v1/...)
        ├── services/
        │     ├── mock_data.py   → MODE 1: synthetic data generator
        │     ├── analytics.py   → sentiment/trend/driver/demographic/confidence engine
        ├── db/models.py     → SQLAlchemy ORM (Postgres)
        └── websocket/manager.py → live topic updates
        ▼
PostgreSQL (+ pgvector, for later embedding phases)
Redis (queues/cache — wired for later real-time pipeline phases)
```

**Frontend never computes analytics.** Every number on screen comes from a JSON response
defined in `backend/app/schemas/topic.py` and consumed via `frontend/src/services/api.ts`.

## 3. Prerequisites

- Docker + Docker Compose v2 (`docker compose version`)
- Ports 3000, 8000, 5432, 6379 free on your machine
- ~3 GB free disk space (Postgres volume + node_modules + pip cache)

No Python or Node installation is required on the host — everything runs inside containers.

## 4. Installation

```bash
git clone <your-repo-url> updates-sih
cd updates-sih
cp .env.example .env
```

Leave `.env` untouched for the default **mock mode** demo — no credentials required.

## 5. Docker Setup (Quick Start)

```bash
docker compose up --build
```

First boot takes 1–3 minutes: Postgres initializes, the backend installs dependencies,
waits for Postgres, auto-creates tables, and — because `DATA_MODE=mock` — automatically
seeds ~24,000 synthetic conversations across 7 topics. You'll see log lines like:

```
updates-backend  | [entrypoint] Postgres is ready.
updates-backend  | [entrypoint] Existing post count: 0
updates-backend  | seed_demo | Generated 4000 synthetic authors and 24000 synthetic posts in memory.
updates-backend  | seed_demo | Inserted 24000/24000 posts...
updates-backend  | seed_demo | Seed complete. The dashboard is ready at http://localhost:3000
updates-frontend | ▲ Next.js 14.2.15 - Local: http://localhost:3000
```

Then open:

- **Dashboard:** http://localhost:3000
- **API docs (Swagger):** http://localhost:8000/docs
- **Health check:** http://localhost:8000/health

### Expected result in the browser

- Homepage shows a hero card for **Reservation Protest** (or whichever topic currently has
  the most conversations), a **Recommended For You** row, and a **Trending & Latest
  Stories** grid — all populated from the database, labeled **DEMO DATA**.
- Clicking a topic opens `/topics/reservation-protest` showing: LIVE badge, conversation
  count, the sentiment donut (≈55% negative / 27% neutral / 18% positive by construction of
  the mock dataset), an AI Insight paragraph generated from those exact numbers, the
  Understand-the-Conversation grid (age/gender explicitly marked **Unavailable** with a
  reason — this is intentional, not a bug), driver cards, three representative voices pulled
  from real stored posts, and a Data Confidence panel.

### Re-seeding

```bash
docker compose exec backend python -m scripts.seed_demo --posts 24000
```

Safe to re-run — it wipes and repopulates only the demo tables.

## 6. Mock Mode (default)

`DATA_MODE=mock` in `.env`. No credentials needed. See `backend/app/services/mock_data.py`
for the generator: realistic English/Hindi/Hinglish phrase banks per topic, temporal bursts
so trend scoring has real growth to detect, and per-post content hashing for de-duplication.

## 7. Replay Mode (scaffolded, implemented in a later phase)

`DATA_MODE=replay` will read historical datasets from `./data/replay` and feed them through
the same ingestion → analytics → API → frontend pipeline at a configurable speed (1x/5x/20x).
The database schema and API contracts already support this; the replay engine itself is
built in Phase 8.

## 8. Live Mode (adapters scaffolded, implemented in later phases)

`DATA_MODE=live` switches the config's `platform_status` property to perform real credential
checks (see `backend/app/core/config.py`). Fill in the relevant block in `.env`:

```env
DATA_MODE=live
X_BEARER_TOKEN=...
REDDIT_CLIENT_ID=...
REDDIT_CLIENT_SECRET=...
YOUTUBE_API_KEY=...
TELEGRAM_BOT_TOKEN=...
META_ACCESS_TOKEN=...
```

Per-platform ingestion adapters (`backend/app/services/ingestion/x.py`, `reddit.py`, etc.)
are built in Phases 9–11. An unavailable platform will never crash the app — the Settings
page (`/settings`) shows live CONNECTED / LIMITED / DISCONNECTED status per platform.

## 9. Downloading Datasets

Training/benchmark datasets (SentiMix, TweetEval, HASOC, Higgs Twitter, Reddit/YouTube
network benchmarks) are used only for **model training and algorithm validation** — never
as live dashboard data. Download instructions and licensing notes will live in
`ml/datasets/README.md`, added in Phase 3.

## 10. Training MuRIL (Phase 3)

`ml/training/train_muril.py` will fine-tune `google/muril-base-cased` on SentiMix for
Hinglish/code-mixed sentiment classification. Not yet implemented — Phase 1 uses a
deterministic mock-sentiment generator (`model_name: "mock-sentiment-seed"`) so the full
pipeline is demonstrable end-to-end before the real model lands.

## 11. Running BERTopic (Phase 4)

Will replace the current heuristic driver-label mapping (`DRIVER_LABELS` in
`backend/app/services/analytics.py`) with real unsupervised topic clustering over sentence
embeddings stored in pgvector.

## 12. Running Graph Analysis (Phase 6)

NetworkX + Leiden/igraph centrality, PageRank, and community detection, visualized via
Cytoscape.js at `/network/:topicId`. Not yet implemented.

## 13. Running the Backend (outside Docker, optional)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+asyncpg://updates:updates@localhost:5432/updates
export DATABASE_URL_SYNC=postgresql+psycopg2://updates:updates@localhost:5432/updates
export REDIS_URL=redis://localhost:6379/0
uvicorn app.main:app --reload
```

## 14. Running the Frontend (outside Docker, optional)

```bash
cd frontend
npm install
export NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api/v1
npm run dev
```

## 15. API Documentation

FastAPI auto-generates interactive docs at **http://localhost:8000/docs** with the full
request/response schema for every endpoint. The response contracts are also defined
explicitly in `backend/app/schemas/topic.py`.

Key endpoints:

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/v1/trends` | Homepage trending topics |
| GET | `/api/v1/stories` | Homepage latest stories |
| GET | `/api/v1/categories` | Category list |
| GET | `/api/v1/topics/{id}` | Topic overview |
| GET | `/api/v1/topics/{id}/sentiment` | Sentiment breakdown |
| GET | `/api/v1/topics/{id}/insight` | AI-generated, data-grounded summary |
| GET | `/api/v1/topics/{id}/demographics` | Geography/language/age/gender/platforms |
| GET | `/api/v1/topics/{id}/drivers` | "What's driving the conversation" |
| GET | `/api/v1/topics/{id}/platforms` | Platform distribution |
| GET | `/api/v1/topics/{id}/voices` | Representative voices |
| GET | `/api/v1/topics/{id}/confidence` | Data-quality/confidence score |
| GET | `/status/sources` | Per-platform connectivity status |
| WS | `/api/v1/ws/topics/{id}` | Live sentiment updates |

## 16. Troubleshooting

**"Could not reach the analytics backend" on the homepage**
Confirm `docker compose ps` shows `updates-backend` as healthy, then check
`docker compose logs backend`. The frontend calls `http://localhost:8000` directly from the
browser (not from inside the frontend container), so port 8000 must be published, not just
internal to the Docker network.

**Homepage loads but shows no topics**
The seed script may not have run yet. Run it manually:
```bash
docker compose exec backend python -m scripts.seed_demo --posts 24000
```

**Postgres fails to become healthy**
Remove the old volume and retry: `docker compose down -v && docker compose up --build`.

**Port already in use**
Another process is bound to 3000/8000/5432/6379. Stop it, or change the left-hand side of
the port mapping in `docker-compose.yml` (e.g. `"3001:3000"`).

**Changes to backend/frontend code don't show up**
Both services bind-mount the source directory for live iteration. If you added a new Python
dependency, rebuild: `docker compose build backend`. For frontend dependencies:
`docker compose build frontend`.

## 17. SIH Demo Instructions

1. `docker compose up --build` on the demo machine ahead of time (models/deps download once).
2. Confirm http://localhost:3000 loads and the DEMO DATA badge is visible.
3. Walk the judges through: Home → click "Reservation Protest" → Topic Analysis page →
   point out the sentiment donut, AI Insight, demographic honesty (age/gender marked
   unavailable — this is a deliberate ethical design choice, not a missing feature), driver
   cards, and the Data Confidence panel.
4. Open http://localhost:8000/docs to show the underlying API contract and that no analytics
   are hard-coded in the frontend.
5. Explain the MOCK → REPLAY → LIVE architecture and that the frontend is provably identical
   regardless of data source (same components, same typed contracts).

## 18. Limitations (Phase 1)

- Sentiment is generated by a deterministic mock generator consistent with each synthetic
  post's text, not yet by MuRIL/TweetEval (Phase 3).
- Topic "drivers" use a heuristic label set per seed topic, not yet BERTopic clustering
  (Phase 4).
- Network topology, influencer detection, and propagation tracking are not yet implemented
  (Phases 6, 12).
- Replay and Live ingestion modes are configured but not yet implemented (Phases 8–11).
- Age/gender demographics are intentionally always reported as unavailable in this phase, in
  line with the ethical requirements in Section 20 below — this will remain true even after
  Live mode ships, unless a specific platform's official API provides authorized aggregate
  demographic data.

## 19. Data Ethics

- No individual demographic profiling, facial recognition, private messages, or
  deanonymization.
- Demographics are aggregate-only, and every demographic result is labeled with its
  `source_type` (`observed` / `platform_aggregate` / `inferred` / `unavailable`).
- Representative "voices" are real, stored public posts — never fabricated — and are shown
  with anonymized author labels by default.
- The AI Insight engine receives only pre-computed structured statistics, never raw posts,
  and cannot invent numbers, quotes, users, or causal claims.
- Cross-platform spread (once implemented) will be described as "earliest observed
  occurrence in available data," never as confirmed causal origin.

## 20. Repository Structure

```
updates-sih/
  docker-compose.yml
  .env.example
  backend/
    app/
      main.py
      core/            # config, logging
      db/              # SQLAlchemy models + session
      schemas/         # Pydantic response contracts
      services/        # mock_data.py, analytics.py (+ ingestion/nlp/graph/ai in later phases)
      api/routes/       # health, trends, topics, live
      websocket/        # connection manager
    scripts/
      seed_demo.py
      entrypoint.sh
    tests/
    requirements.txt
    Dockerfile
  frontend/
    src/
      app/              # Next.js app router pages
      components/       # Hero, Sidebar, TopBar, charts, etc.
      services/api.ts   # typed API client
      types/index.ts    # TypeScript contracts mirroring backend schemas
    package.json
    Dockerfile
  data/
    raw/  processed/  replay/   # populated in later phases
```

## Next Phases

See the SIH build plan for Phases 2–12 (unified SocialPost CRUD, MuRIL/TweetEval/SentiMix
sentiment, BERTopic, trend detection refinements, NetworkX + Cytoscape network page, AI
insight via a real LLM, replay engine, X/Reddit/YouTube/Telegram/Meta adapters, and
propagation/anomaly detection). Each phase will extend this exact architecture without
breaking the API contracts already shipped in Phase 1.
