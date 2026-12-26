# Meterline – LLM Cost Optimizer

Meterline is an intelligent LLM cost optimization platform that helps businesses analyze AI workloads, compare model pricing, identify cost-saving opportunities, and reduce monthly AI infrastructure expenses.

## Features

- **Workload Management:** Add and manage multiple AI workloads.
- **Plain-English Intake:** Convert workload descriptions into structured input fields.
- **Multi-Provider Comparison:** Compare models across multiple AI providers.
- **Cost Analysis:** Calculate monthly input, output, and total API costs.
- **Optimization Engine:** Identify savings through model selection, caching, batch processing, and committed capacity.
- **Savings Dashboard:** View current costs, optimized costs, monthly savings, and annual savings.
- **Model Recommendations:** Discover suitable lower-cost models based on quality requirements.
- **Visual Analytics:** Understand cost breakdowns through charts.
- **Report Management:** Save and share workload analysis reports.
- **Lead Capture:** Store business enquiries in SQLite with validation and rate limiting.

## Technology Stack

### Frontend
- React
- TypeScript
- Vite
- CSS

### Backend
- Python
- FastAPI
- Pydantic
- SQLite

### Testing
- Pytest
- HTTPX
- FastAPI TestClient

## Project Structure

```text
meterline/
├── backend/
│   ├── tests/
│   │   ├── test_ai_intake.py
│   │   ├── test_cost_engine.py
│   │   └── test_optimization.py
│   ├── main.py
│   ├── ai_intake.py
│   └── meterline.db
├── src/
│   ├── WorkloadForm.tsx
│   └── WorkloadForm.css
├── README.md
└── package.json
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd meterline
```

### 2. Start the backend

```bash
cd backend
python -m venv venv
```

Windows:

```powershell
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start FastAPI:

```bash
uvicorn main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Start the frontend

Open another terminal:

```bash
cd meterline
npm install
npm run dev
```

Open the frontend URL shown in your terminal.

## Automated Testing

Run the backend tests:

```bash
cd backend
python -m pytest tests -v
```

Current test coverage includes:

- AI intake input validation.
- Valid workload extraction.
- Monthly cost calculations.
- Zero input and output token costs.
- Invalid model handling.
- Provider validation.
- Optimization savings calculations.
- Savings breakdown validation.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/workloads` | Analyze workloads |
| GET | `/models` | Retrieve model catalogue |
| POST | `/ai/intake` | Extract workload information |
| POST | `/reports` | Save reports |
| GET | `/reports/{report_id}` | Retrieve reports |
| POST | `/leads` | Save business enquiries |

## Security and Validation

- Pydantic request validation.
- Email validation.
- Input length restrictions.
- Report ID validation.
- Basic IP-based lead submission rate limiting.

## Project Status

Development and testing are in progress. Deployment and production configuration are pending.

## License

This project is developed as part of a web development internship assignment.