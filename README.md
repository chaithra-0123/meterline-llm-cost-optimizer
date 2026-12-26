# Meterline – AI LLM Cost Optimizer

**Meterline** helps teams understand their AI API spending, compare model costs, and identify opportunities to reduce LLM expenses without blindly sacrificing quality.

## Live Application

- **Frontend:** https://meterline-llm-cost-optimizer-7rey.onrender.com
- **Backend API:** https://meterline-backend-9a7z.onrender.com
- **API Documentation:** https://meterline-backend-9a7z.onrender.com/docs

## Screenshots

### 1. Landing Page
## Screenshots

### Landing Page
![Landing Page](docs/screenshots/landing.png)

### Workload Analysis
![Workload Analysis](docs/screenshots/workload.png)

### Cost Optimization Results
![Results](docs/screenshots/results.png)
## Overview

Meterline is an AI cost optimization application designed to help users:

- Describe their existing AI workload.
- Extract workload information using AI assistance.
- Estimate current monthly AI API costs.
- Compare alternative AI models.
- Identify potential cost-saving opportunities.
- Understand savings from model optimization, prompt caching, batch processing, capacity planning, and request routing.
- View optimization results and model recommendations.
- Generate and share optimization reports.

The application provides estimates to support decision-making. Actual costs and performance depend on provider pricing, usage, and workload requirements.

## Key Features

- **AI Workload Extraction:** Convert natural-language workload descriptions into structured information.
- **Cost Estimation:** Calculate estimated monthly and annual AI spending.
- **Model Recommendations:** Compare available models based on estimated cost and quality requirements.
- **Savings Analysis:** Break down potential savings across optimization strategies.
- **Workload Management:** Analyze multiple AI workloads.
- **Optimization Reports:** View and share cost optimization results.
- **User Authentication:** Support account registration and login.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | CSS |
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| AI Integration | Gemini API |
| Testing | Pytest |

## Architecture

Meterline follows a frontend-backend architecture.

1. The React frontend collects workload information.
2. The FastAPI backend validates and processes requests.
3. The AI integration helps extract structured workload information.
4. The cost engine calculates estimated spending and potential savings.
5. Results are returned to the frontend for presentation.

See [ARCHITECTURE.md](ARCHITECTURE.md) for more details.

## Getting Started

### Prerequisites

- Node.js 22 or later
- Python 3.11 or later
- npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/chaithra-0123/meterline-llm-cost-optimizer.git
cd meterline-llm-cost-optimizer
```

### 2. Backend Setup

Open a terminal in the project root:

```bash
cd backend
python -m venv venv
```

Activate the virtual environment.

**Windows:**

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend runs at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at the local address shown in your terminal, usually:

`http://localhost:5173`

## Environment Variables

Configure the required environment variables in your backend environment.

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Gemini API authentication |
| `METERLINE_AUTH_SECRET` | Authentication secret |
| `METERLINE_AI_DAILY_BUDGET_USD` | Daily AI usage budget |

Use the project's `.env.example` file as the configuration reference.

**Important:** Never commit real API keys or secret values to GitHub.

## Engineering Decisions and Trade-offs

### 1. React with TypeScript

Used React and TypeScript to build a component-based frontend with improved type safety.

### 2. Deterministic Cost Calculations

Cost calculations use explicit pricing data and formulas instead of asking an AI model to calculate financial estimates. This makes the calculations more predictable and transparent.

### 3. SQLite Database

SQLite was selected for the prototype to simplify local development. A managed PostgreSQL database would be a suitable next step for a production deployment.

### 4. Guest-first Experience

Users can explore the cost optimization workflow without immediately creating an account, reducing friction during initial product discovery.

### 5. Separate Optimization Levers

Savings opportunities are presented separately so users can understand the estimated contribution of each optimization strategy.

## Testing

Run backend tests:

```bash
cd backend
pytest
```

Run frontend linting:

```bash
cd frontend
npm run lint
```

Build the frontend:

```bash
npm run build
```

See [TESTS.md](TESTS.md) for testing details.

## Project Documentation

The repository includes the following supporting documents:

- [Architecture](ARCHITECTURE.md)
- [Build Log](BUILD_LOG.md)
- [Retrospective](RETRO.md)
- [Testing](TESTS.md)
- [Pricing Sources](PRICING_SOURCES.md)
- [Model Tiers](MODEL_TIERS.md)
- [Prompts](PROMPTS.md)
- [Go-to-Market Strategy](GTM.md)
- [Unit Economics](UNIT_ECONOMICS.md)
- [Customer Conversations](CUSTOMER_CONVERSATIONS.md)
- [Landing Page Copy](LANDING_COPY.md)
- [Product Metrics](METRICS.md)

## Current Limitations

- Cost estimates depend on the accuracy and availability of model pricing information.
- Estimated savings do not guarantee equivalent real-world performance.
- Model recommendations should be validated against actual workload quality.
- SQLite is currently used for the prototype database.
- Production-scale usage would require additional infrastructure, monitoring, and validation.

## Future Improvements

- Integration with additional AI providers.
- Managed PostgreSQL database.
- Real-time AI spending analytics.
- More advanced model routing.
- Improved caching and batch optimization recommendations.
- Production monitoring and usage dashboards.

## Demo Video

Demo video: Not recorded yet.

## Author

**B. Chaithra**

Python Full Stack Developer

GitHub: https://github.com/chaithra-0123

---

*Meterline – Make every AI token work harder.*# Meterline – AI LLM Cost Optimizer

**Meterline** helps teams understand their AI API spending, compare model costs, and identify opportunities to reduce LLM expenses without blindly sacrificing quality.

## Live Application

- **Frontend:** https://meterline-llm-cost-optimizer-7rey.onrender.com
- **Backend API:** https://meterline-backend-9a7z.onrender.com
- **API Documentation:** https://meterline-backend-9a7z.onrender.com/docs

## Screenshots

### 1. Landing Page

![Meterline Landing Page](docs/screenshots/landing.webp)

### 2. Workload Analysis

![Meterline Workload Analysis](docs/screenshots/workload.webp)

### 3. Cost Optimization Results

![Meterline Cost Optimization Results](docs/screenshots/results.webp)

## Overview

Meterline is an AI cost optimization application designed to help users:

- Describe their existing AI workload.
- Extract workload information using AI assistance.
- Estimate current monthly AI API costs.
- Compare alternative AI models.
- Identify potential cost-saving opportunities.
- Understand savings from model optimization, prompt caching, batch processing, capacity planning, and request routing.
- View optimization results and model recommendations.
- Generate and share optimization reports.

The application provides estimates to support decision-making. Actual costs and performance depend on provider pricing, usage, and workload requirements.

## Key Features

- **AI Workload Extraction:** Convert natural-language workload descriptions into structured information.
- **Cost Estimation:** Calculate estimated monthly and annual AI spending.
- **Model Recommendations:** Compare available models based on estimated cost and quality requirements.
- **Savings Analysis:** Break down potential savings across optimization strategies.
- **Workload Management:** Analyze multiple AI workloads.
- **Optimization Reports:** View and share cost optimization results.
- **User Authentication:** Support account registration and login.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Styling | CSS |
| Backend | Python, FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| AI Integration | Gemini API |
| Testing | Pytest |

## Architecture

Meterline follows a frontend-backend architecture.

1. The React frontend collects workload information.
2. The FastAPI backend validates and processes requests.
3. The AI integration helps extract structured workload information.
4. The cost engine calculates estimated spending and potential savings.
5. Results are returned to the frontend for presentation.

See [ARCHITECTURE.md](ARCHITECTURE.md) for more details.

## Getting Started

### Prerequisites

- Node.js 22 or later
- Python 3.11 or later
- npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/chaithra-0123/meterline-llm-cost-optimizer.git
cd meterline-llm-cost-optimizer
```

### 2. Backend Setup

Open a terminal in the project root:

```bash
cd backend
python -m venv venv
```

Activate the virtual environment.

**Windows:**

```bash
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

Backend runs at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

The frontend runs at the local address shown in your terminal, usually:

`http://localhost:5173`

## Environment Variables

Configure the required environment variables in your backend environment.

| Variable | Purpose |
|---|---|
| `GEMINI_API_KEY` | Gemini API authentication |
| `METERLINE_AUTH_SECRET` | Authentication secret |
| `METERLINE_AI_DAILY_BUDGET_USD` | Daily AI usage budget |

Use the project's `.env.example` file as the configuration reference.

**Important:** Never commit real API keys or secret values to GitHub.

## Engineering Decisions and Trade-offs

### 1. React with TypeScript

Used React and TypeScript to build a component-based frontend with improved type safety.

### 2. Deterministic Cost Calculations

Cost calculations use explicit pricing data and formulas instead of asking an AI model to calculate financial estimates. This makes the calculations more predictable and transparent.

### 3. SQLite Database

SQLite was selected for the prototype to simplify local development. A managed PostgreSQL database would be a suitable next step for a production deployment.

### 4. Guest-first Experience

Users can explore the cost optimization workflow without immediately creating an account, reducing friction during initial product discovery.

### 5. Separate Optimization Levers

Savings opportunities are presented separately so users can understand the estimated contribution of each optimization strategy.

## Testing

Run backend tests:

```bash
cd backend
pytest
```

Run frontend linting:

```bash
cd frontend
npm run lint
```

Build the frontend:

```bash
npm run build
```

See [TESTS.md](TESTS.md) for testing details.

## Project Documentation

The repository includes the following supporting documents:

- [Architecture](ARCHITECTURE.md)
- [Build Log](BUILD_LOG.md)
- [Retrospective](RETRO.md)
- [Testing](TESTS.md)
- [Pricing Sources](PRICING_SOURCES.md)
- [Model Tiers](MODEL_TIERS.md)
- [Prompts](PROMPTS.md)
- [Go-to-Market Strategy](GTM.md)
- [Unit Economics](UNIT_ECONOMICS.md)
- [Customer Conversations](CUSTOMER_CONVERSATIONS.md)
- [Landing Page Copy](LANDING_COPY.md)
- [Product Metrics](METRICS.md)

## Current Limitations

- Cost estimates depend on the accuracy and availability of model pricing information.
- Estimated savings do not guarantee equivalent real-world performance.
- Model recommendations should be validated against actual workload quality.
- SQLite is currently used for the prototype database.
- Production-scale usage would require additional infrastructure, monitoring, and validation.

## Future Improvements

- Integration with additional AI providers.
- Managed PostgreSQL database.
- Real-time AI spending analytics.
- More advanced model routing.
- Improved caching and batch optimization recommendations.
- Production monitoring and usage dashboards.

## Demo Video

Demo video: Not recorded yet.

## Author

**B. Chaithra**

Python Full Stack Developer

GitHub: https://github.com/chaithra-0123

---

*Meterline – Make every AI token work harder.*