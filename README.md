# BrowserPilot AI — Autonomous Browser Agent

BrowserPilot AI turns a plain-English instruction into a fully automated browser
session: it plans the task with Gemini, drives a real Chromium browser with
Playwright, extracts and validates data, and hands back a PDF/CSV/JSON report —
all visible live in a glassmorphism "mission control" dashboard.

> **Build status:** Two workflows are fully wired end-to-end against real
> websites: **Shopping Comparison** (Amazon India vs Flipkart) and
> **News Assistant** (Google News + Gemini summarization). The Planner
> correctly classifies the other six workflows described in the brief
> (job search, flight comparison, hotel comparison, restaurant finder,
> weather assistant, form filling) and shows the plan it *would* execute,
> but their browser automation isn't wired up yet — see [Roadmap](#roadmap).
> This is a deliberate phased build, not a hidden gap: nothing in this repo
> fakes success on an unimplemented workflow.

---

## 1. Architecture

```
User Input
   │
   ▼
Planner Agent  ──── Gemini classifies workflow + builds numbered step plan
   │
   ▼
Execution Queue (Orchestrator) ── logs every stage to SQLite
   │
   ▼
Browser Agent  ──── Playwright: navigate, click, type, extract, screenshot
   │        │
   │        └── Vision Agent (Gemini multimodal) — fallback when a selector
   │            can't be found, so a stale selector never crashes the run
   ▼
Validation Agent ── drops empty/malformed records, flags issues
   │
   ▼
Report Agent  ──── pandas (CSV) + reportlab (PDF) + JSON
   │
   ▼
Result → SQLite → Dashboard (polls live status + logs)
```

Memory Agent runs alongside every task, recording recent instructions,
frequent searches, and favorite (most-visited) websites for the dashboard's
Memory panel.

### Folder structure

```
backend/
  agents/        orchestrator, validation agent, (report agent = reports/)
  api/           FastAPI routes + pydantic schemas
  browser/       Playwright browser agent + Gemini vision fallback agent
  database/      SQLite connection + schema + query helpers
  memory/        memory agent (recent tasks / favorites / frequent searches)
  planner/       Gemini-backed planner agent
  reports/       PDF / CSV / JSON report generator
  workflows/     shopping_workflow.py, news_workflow.py, stub_workflow.py
  screenshots/   saved screenshots (created at runtime)
  reports_output/ generated reports (created at runtime)
  logs/          reserved for file-based logs if you enable them
  main.py        FastAPI entrypoint
  config.py      env-driven settings
frontend/
  src/
    api/         axios client wrapping the backend
    components/  Sidebar, TaskInput, FlightPathStepper, ExecutionLog, ...
    pages/       Dashboard, History
```

---

## 2. Prerequisites

- Python 3.11+
- Node.js 18+
- A Gemini API key ([aistudio.google.com](https://aistudio.google.com/app/apikey))

---

## 3. Backend setup

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Download the Chromium binary Playwright drives (one-time, ~150MB)
playwright install chromium

cp .env.example .env
# then edit .env and set GEMINI_API_KEY=...

uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API is now live at `http://localhost:8000` (interactive docs at `/docs`).
`main.py` creates `database/browserpilot.db`, `screenshots/`, and
`reports_output/` automatically on first run.

### Backend environment variables (`backend/.env`)

| Variable | Default | Description |
|---|---|---|
| `AI_PROVIDER` | `gemini` | `gemini` or `openai` |
| `GEMINI_API_KEY` | — | required if `AI_PROVIDER=gemini` |
| `GEMINI_MODEL` | `gemini-2.0-flash` | planner + vision + summarization model |
| `OPENAI_API_KEY` | — | required if `AI_PROVIDER=openai` |
| `HEADLESS` | `true` | set `false` to watch Chromium run locally |
| `BROWSER_TIMEOUT_MS` | `30000` | default Playwright timeout |
| `NAV_RETRY_COUNT` | `2` | navigation retries before a step fails |
| `CORS_ORIGINS` | `http://localhost:5173` | comma-separated allowed origins |

---

## 4. Frontend setup

```bash
cd frontend
npm install
cp .env.example .env       # VITE_API_BASE_URL=http://localhost:8000
npm run dev
```

Open `http://localhost:5173`. Type a task (or click one of the example
chips) and press **Launch** — the flight-path stepper, live execution log,
browser status panel, and results table update in real time via polling.

---

## 5. API reference

| Method | Path | Description |
|---|---|---|
| `POST` | `/api/plan` | Preview the AI Planner's breakdown without running the browser |
| `POST` | `/api/execute` | Start a full autonomous run, returns `{id, status, ...}` immediately |
| `GET` | `/api/tasks/{id}` | Poll a task's status, result, and logs |
| `GET` | `/api/history?limit=` | List past tasks |
| `DELETE` | `/api/history` | Clear all task/log/report history |
| `GET` | `/api/reports?limit=` | List generated reports |
| `GET` | `/api/memory` | Recent tasks, frequent searches, favorite sites |
| `GET` | `/files/reports/{filename}` | Download a generated PDF/CSV/JSON |
| `GET` | `/files/screenshots/{filename}` | View a saved screenshot |

---

## 6. How a task actually runs

1. `POST /api/execute` creates a `tasks` row and schedules
   `Orchestrator.run_task` as a FastAPI background task, returning the task
   id immediately (non-blocking).
2. The **Planner Agent** calls Gemini with a strict JSON-only prompt,
   classifying the instruction into a workflow and producing an ordered
   step list (`planner/planner_agent.py`).
3. The **Browser Agent** launches Chromium via Playwright
   (`browser/browser_agent.py`) and exposes retryable primitives: click,
   type, select, checkbox, upload, scroll, extract text/table/prices,
   screenshot, tab switching.
4. The active **workflow** (`workflows/shopping_workflow.py` or
   `news_workflow.py`) drives those primitives against real sites. If an
   extraction comes back empty, it calls the **Vision Agent**
   (`browser/vision_agent.py`), which screenshots the page and asks Gemini's
   multimodal model to locate the element, rather than raising — the
   pipeline never crashes on a stale selector.
5. The **Validation Agent** drops empty/duplicate records and flags issues.
6. The **Report Agent** (`reports/report_generator.py`) writes PDF (via
   reportlab), CSV (via pandas), and JSON.
7. Every stage is logged to SQLite (`database/db.py`) with a timestamp, so
   the dashboard's Execution Log and flight-path stepper are driven by real
   task state, not a client-side animation.

---

## 7. Deployment

### Backend → Render
1. Push this repo to GitHub.
2. New **Web Service** on Render, root directory `backend/`.
3. Build command: `pip install -r requirements.txt && playwright install --with-deps chromium`
4. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables from the table above (`GEMINI_API_KEY`, `CORS_ORIGINS=https://<your-vercel-domain>`).

### Frontend → Vercel
1. New Project, root directory `frontend/`.
2. Framework preset: Vite.
3. Environment variable: `VITE_API_BASE_URL=https://<your-render-domain>`.
4. Deploy.

---

## 8. Security

- Never bypasses authentication or CAPTCHAs.
- Never automates payment flows or handles sensitive personal data.
- Targets public websites and demo forms only.
- API keys are read from environment variables only, never hardcoded.

---

## 9. Demo script (2 minutes)

1. Open the dashboard, click the **"Compare the cheapest laptops under
   ₹70000"** example chip, hit Launch.
2. Point out the flight-path stepper advancing through Planning → Launching
   Browser → Searching → Extracting → Comparing → Generating Report →
   Completed, with the Execution Log streaming real timestamps alongside it.
3. Once complete, show the Extracted Data table, the Recommendation card,
   and download the generated PDF from Recent Reports.
4. Switch to Flight History to show the task persisted with its status.
5. Run the **"Find the latest AI news and summarize it"** chip to show a
   second live workflow (Google News + Gemini summarization).

---

## 10. Roadmap

- Wire real automation for job search, flight comparison, hotel comparison,
  restaurant finder, weather assistant, and demo form filling (currently
  return an honest "not yet implemented" result via `stub_workflow.py`,
  while still returning a correct plan preview from the Planner).
- Multi-tab parallel browsing across sites for a single task.
- Voice commands (Speech-to-Text / Text-to-Speech).
- Live browser preview (streamed frames instead of periodic screenshots).

## 11. A note on scraping selectors

Amazon and Flipkart change their DOM structure periodically to deter
scraping. `workflows/shopping_workflow.py` documents the selectors in use
and is written so a stale selector degrades gracefully (empty extraction →
Vision Agent fallback → validation flags the issue) instead of crashing the
task. If a selector goes stale, open the page in a real browser, inspect
the product card markup, and update the selector constants at the top of
the workflow file.
