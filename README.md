# Meterline — LLM Cost Optimizer

Meterline is a React and FastAPI prototype for developers and engineering leads who want to estimate LLM API spend, compare model options, and understand possible savings from model choice, caching, batch processing, routing, and committed capacity. The calculator is usable without an account; optional registration is available for the account-flow experience.

## Screenshots and demo

- `docs/screenshots/landing.png` — capture the landing page after running the app.
- `docs/screenshots/workload.png` — capture the workload input and AI intake.
- `docs/screenshots/results.png` — capture a representative results page.
- Demo video: **Not recorded yet — add the public video URL before submission.**

These are submission items, not fabricated screenshots or a claimed demo.

## Quick start

### Requirements

- Node.js 22 or newer and npm
- Python 3.11 or newer

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

The API is available at `http://127.0.0.1:8000` and Swagger docs at `/docs`.

### Frontend

In a second terminal, from the repository root:

```bash
npm ci
npm run dev
```

Open the Vite URL (normally `http://localhost:5173`). The frontend uses `VITE_API_BASE_URL`; set it to the deployed FastAPI URL for production.

### Environment

Copy `.env.example` to `backend/.env` for local backend configuration. Set `GEMINI_API_KEY` to enable Gemini intake. Without it, rule-based extraction keeps the form usable. Set a long random `METERLINE_AUTH_SECRET` before enabling account registration in a deployed environment. `METERLINE_AI_DAILY_BUDGET_USD` defaults to 5; the current request-reservation guard reserves $0.01 per AI call and caps the app at 500 calls/day at the default.

Never commit `.env`, API keys, or a production database. The included `.env.example` contains placeholders only.

## Decisions

1. **React + TypeScript + Vite:** quick client iteration with compile-time checking; FastAPI remains a separate API service.
2. **Deterministic cost calculations:** an LLM may help extract workload fields, but it never chooses prices or calculates savings.
3. **SQLite for the take-home:** simple local persistence for reports, leads, and optional accounts; move to managed Postgres for a multi-instance production deployment.
4. **Guest-first product flow:** the assignment asks visitors to see results before email capture and does not require login. Optional account screens are included, but guest access remains available.
5. **Sequential savings levers:** each discount is applied to the remaining cost after the previous lever, rather than repeatedly discounting the original bill. This reduces double counting but is still an estimate, not a provider quote.

## Tests

```bash
python -m pytest backend/tests -q
npm run lint
npm run build
```

See `TESTS.md`, `ARCHITECTURE.md`, `PRICING_SOURCES.md`, and `MODEL_TIERS.md` for implementation notes and limitations.

## Deployment status

No public deployment URL, GitHub repository URL, or green hosted CI run is claimed in this archive. Configure the backend and frontend hosts, set the environment variables, push to GitHub, and add the resulting URLs here before submission.
