# Arbix AI — Scoring Application

A small end-to-end credit-like scoring application built for the Arbix AI Full-Stack Engineer practical exercise.

---

## What This Application Does

This app lets a user enter basic agricultural/financial details into a web form, sends them to a backend scoring engine, and displays a computed score along with three human-readable reason codes explaining the score.

Think of it like a simplified loan-eligibility checker for farmers:

1. You fill in four fields (land size, crop type, repayment history, income band).
2. You click "Get Score".
3. The backend computes a score from 0 to 100 and returns three reasons.
4. The frontend displays the result (or any errors).

---

## Tech Stack

| Layer    | Technology                        |
| -------- | --------------------------------- |
| Backend  | Python 3.11+, FastAPI, Pydantic   |
| Frontend | React 18, TypeScript, Vite        |
| Tests    | pytest + pytest-asyncio, httpx    |

---

## Project Structure

```
/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI app with POST /score endpoint
│   │   ├── models.py         # Pydantic request/response models
│   │   ├── scoring.py        # Rule-based scoring engine
│   │   └── logger.py         # Structured audit logging
│   ├── tests/
│   │   ├── __init__.py
│   │   └── test_score.py     # Unit tests (happy + error paths)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── main.tsx          # React entry point
│   │   ├── App.tsx           # Form, result display, log panel
│   │   ├── api.ts           # API call with request/response logging
│   │   ├── logger.ts        # Client-side console + in-memory logger
│   │   └── index.css        # Minimal styling
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── README.md
└── LLM_NOTES.md
```

---

## How to Run (Step by Step)

You will need two terminal windows — one for the backend, one for the frontend.

### Prerequisites

- **Python 3.11 or newer** — [Download here](https://www.python.org/downloads/)
- **Node.js 18 or newer** — [Download here](https://nodejs.org/)
- **npm** comes bundled with Node.js, so no separate install needed.

---

### Step 1 — Start the Backend (Python API)

Open a terminal and navigate to the `backend/` folder:

```bash
cd backend
```

Create a virtual environment (one-time setup):

```bash
python -m venv venv
```

Activate the virtual environment:

- **Windows (Command Prompt):** `venv\Scripts\activate`
- **Windows (PowerShell):** `venv\Scripts\Activate.ps1`
- **macOS / Linux:** `source venv/bin/activate`

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the API server:

```bash
uvicorn app.main:app --reload --port 8000
```

You should see output like:

```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

> **The backend runs on port 8000.**
> You can test it directly at: http://localhost:8000/docs (interactive Swagger UI).

---

### Step 2 — Start the Frontend (React UI)

Open a **second** terminal and navigate to the `frontend/` folder:

```bash
cd frontend
```

Install dependencies (one-time setup):

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

You should see output like:

```
VITE v5.x.x  ready in 300ms
➜  Local:   http://localhost:5173/
```

> **The frontend runs on port 5173.**
> Open http://localhost:5173 in your browser.

---

### How the Two Servers Talk to Each Other

```
Browser (you)
    │
    ▼
Frontend  (http://localhost:5173)
    │
    │  Vite proxy forwards /score requests
    ▼
Backend   (http://localhost:8000/score)
    │
    │  Computes score, logs audit entry
    ▼
Returns JSON response back to the browser
```

The Vite dev server is configured to **proxy** any request to `/score` to the backend at port 8000. This means you never need to worry about CORS or typing the backend URL — just open the frontend and it handles the rest.

---

### Step 3 — Run the Tests

In the `backend/` folder (with the virtual environment active):

```bash
pytest tests/ -v
```

This runs:
- **Happy-path test** — valid input returns 200 with correct response shape.
- **Validation tests** — missing fields, negative land area, out-of-range repayment score, and invalid income band all return 422.

---

## Ports Summary

| Service  | URL                          | Port |
| -------- | ---------------------------- | ---- |
| Backend  | http://localhost:8000        | 8000 |
| Frontend | http://localhost:5173        | 5173 |
| API Docs | http://localhost:8000/docs   | 8000 |

---

## Input Fields Explained

| Field                      | What It Means                                      | Valid Values              |
| -------------------------- | -------------------------------------------------- | ------------------------- |
| Land Area (acres)          | How much farmland the applicant owns                | Any positive number       |
| Crop Type                  | What crop they grow                                 | Any non-empty text        |
| Repayment History Score    | How well they've repaid past loans (0 = worst)      | Number from 0 to 100     |
| Annual Income Band         | Their yearly income bracket                         | `<2L`, `2–5L`, `5–10L`, `>10L` |

---

## Scoring Logic

The score is a weighted composite of three factors:

| Factor             | Weight | How It Works                                    |
| ------------------ | ------ | ----------------------------------------------- |
| Repayment History  | 40%    | Direct use of the 0–100 input score             |
| Income Band        | 35%    | Mapped to a sub-score (20 / 50 / 75 / 95)      |
| Land Area          | 25%    | Bucketed: <1 acre=20, <3=45, <10=70, 10+=95    |

The final score is `(repayment×40 + income×35 + land×25) / 100`, clamped to 0–100.

Three reason codes are always returned — one per factor — describing the applicant's standing in that area (e.g., `good_repayment`, `mid_income_band`, `medium_landholding`).

---

## Audit Logging

Every scoring request is logged as a structured JSON line to the console (stdout). Example:

```json
{
  "event": "score_request",
  "request_id": "a1b2c3d4-...",
  "timestamp": "2025-05-02T10:30:00+00:00",
  "input": {
    "land_area_acres": 5.0,
    "crop_type": "wheat",
    "repayment_history_score": 85,
    "annual_income_band": "2–5L"
  },
  "output": {
    "score": 62.25,
    "reason_codes": ["excellent_repayment", "mid_income_band", "medium_landholding"]
  }
}
```

Sensitive data is not logged. The log is designed to be easily parseable by log aggregation tools.

---

## Frontend Logging

The React app also logs every request and response:
- **Console:** Open browser DevTools → Console tab to see timestamped REQUEST/RESPONSE/ERROR entries.
- **UI Log Panel:** A collapsible "Request / Response Log" section at the bottom of the page shows all entries as structured JSON.

---

## Design Choices and Tradeoffs

- **FastAPI + Pydantic** — Chosen for built-in async support, automatic validation, and auto-generated API docs at `/docs`.
- **Rule-based scoring** — Simple weighted formula. Easy to understand, test, and extend. No ML overhead.
- **Vite proxy** — Avoids CORS complexity during development. In production you'd serve the frontend build from the same origin or configure proper CORS.
- **No database** — Kept things simple within the time-box. Audit logs go to stdout. Adding SQLite persistence would be a natural next step.
- **Structured JSON logging** — Production-friendly format that works with any log aggregation pipeline.

---

## What I Would Improve With 2 More Hours

- Add SQLite persistence for audit logs (queryable history).
- Add a `/history` endpoint to retrieve past scoring requests.
- Add frontend unit tests (e.g., with Vitest + React Testing Library).
- Add rate limiting and request size limits.
- Add a simple drift-check endpoint comparing score distributions.

---

## Time-Box Details

- **Start time (IST):** _[fill in your actual start time]_
- **End time (IST):** _[fill in your actual end time]_
- **Approximate total time spent:** _[fill in]_
- **What was completed:** Backend API with validation, scoring, audit logging, tests. React frontend with form, result display, error handling, and client-side logging.
- **What was skipped:** Database persistence,setup, frontend tests.

---

## LLM / Tool Usage Disclosure

- **Tool used:** chatgpt and the claude Opus 4.6
- **Where/how used:** Used to scaffold the project structure, generate the FastAPI backend, React frontend, tests, and documentation.
- **What I personally checked, changed, or corrected:** Reviewed all generated code for correctness, verified validation logic, tested the API manually, confirmed the scoring formula produces sensible results, and adjusted the logging to exclude sensitive fields.

See `LLM_NOTES.md` for detailed prompt examples and corrections.
