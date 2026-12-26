# Meterline – System Architecture

## 1. Overview

Meterline is a full-stack LLM cost optimization application.

It uses a React frontend, FastAPI backend, and SQLite database to analyze AI workloads, calculate costs, recommend alternative models, and identify potential savings.

## 2. Architecture

```text
              USER
                |
                v
       React + TypeScript
          (Frontend)
                |
             HTTP API
                |
                v
          FastAPI Backend
                |
       +--------+---------+
       |        |         |
       v        v         v
   Workload  Cost      Optimization
   Validation Engine     Engine
       |        |         |
       +--------+---------+
                |
                v
          SQLite Database
                |
        Reports and Leads
```

## 3. Frontend Architecture

**Technology:** React, TypeScript, Vite, CSS.

Responsibilities:
- Collect workload information.
- Support multiple workloads.
- Submit workload data to backend APIs.
- Display cost analysis and recommendations.
- Display savings charts.
- Allow report sharing.
- Collect business lead information.

Main frontend file:
- `src/WorkloadForm.tsx`
- `src/WorkloadForm.css`

## 4. Backend Architecture

**Technology:** Python, FastAPI, Pydantic.

Main backend file: `backend/main.py`

Responsibilities:

- Validate workload requests.
- Maintain the model pricing catalogue.
- Calculate monthly costs.
- Compare model alternatives.
- Calculate optimization savings.
- Save reports and leads.
- Provide API endpoints to the frontend.

## 5. Workload Processing Flow

1. User enters workload information manually or through plain-English intake.
2. Backend validates the submitted information.
3. The cost engine calculates current monthly expenses.
4. The optimization engine evaluates suitable alternative models.
5. Potential savings are calculated.
6. Results are returned to the frontend.
7. Reports are saved in SQLite.

## 6. Cost Optimization Strategy

Meterline evaluates these optimization opportunities:

1. **Model optimization:** Find lower-cost models that meet the selected quality requirement.
2. **Caching:** Estimate savings from repeated input tokens when supported by the selected model.
3. **Batch processing:** Apply eligible batch discounts.
4. **Committed capacity:** Estimate additional savings for eligible workloads.

Savings are applied sequentially to the remaining cost to avoid counting the same savings twice.

## 7. Database Architecture

**Database:** SQLite

The database stores:
- Workload analysis reports.
- Report identifiers.
- Lead information.
- Associated report references.

## 8. AI Intake

The current intake implementation uses local rule-based text extraction to identify workload details.

Extracted values are returned for user review before analysis.

The implementation currently provides a local fallback rather than a live LLM-powered extraction service.

## 9. API Communication

The frontend communicates with the backend through HTTP requests.

Main endpoints:

- `POST /workloads`
- `GET /models`
- `POST /ai/intake`
- `POST /reports`
- `GET /reports/{report_id}`
- `POST /leads`

## 10. Testing Architecture

Pytest and FastAPI TestClient are used for automated backend testing.

Current automated tests cover:
- AI intake validation.
- Cost calculations.
- Invalid model and provider handling.
- Optimization savings calculations.

## 11. Future Improvements

- Production deployment.
- Live LLM-powered workload extraction.
- Persistent production-grade rate limiting.
- Email notifications.
- Expanded automated testing.
- Public report metadata and social sharing support.