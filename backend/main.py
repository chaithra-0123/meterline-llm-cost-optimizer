
import html
import json
import sqlite3
import time
import uuid
import os
import re
import hmac
import hashlib
import base64
from collections import defaultdict, deque
from pathlib import Path
from ai_intake import router as ai_intake_router

from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field


# 1. APPLICATION

app = FastAPI(
    title="Meterline API",
    description="LLM Cost Optimization Backend",
    version="1.2.0",
)

app.mount(
    "/static",
    StaticFiles(directory=Path(__file__).parent / "static"),
    name="static",
)

app.include_router(ai_intake_router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://meterline-llm-cost-optimizer-7rey.onrender.com",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. BASIC REQUEST PROTECTION

REQUEST_LIMITS = {
    "/workloads": (30, 60),
    "/ai/intake": (10, 60),
    "/auth/register": (5, 3600),
    "/auth/login": (10, 900),
    "/reports": (10, 60),
    "/leads": (5, 60),
}

request_history = defaultdict(deque)
MAX_REQUEST_SIZE = 100_000


@app.middleware("http")
async def protect_requests(request: Request, call_next):
    content_length = request.headers.get("content-length")

    if content_length:
        try:
            if int(content_length) > MAX_REQUEST_SIZE:
                return JSONResponse(
                    status_code=413,
                    content={"detail": "Request body is too large."},
                )
        except ValueError:
            return JSONResponse(
                status_code=400,
                content={"detail": "Invalid content length."},
            )

    path = request.url.path
    limit_config = REQUEST_LIMITS.get(path)

    if limit_config:
        max_requests, window_seconds = limit_config
        client_ip = request.client.host if request.client else "unknown"
        key = f"{client_ip}:{path}"

        now = time.time()
        history = request_history[key]

        while history and now - history[0] > window_seconds:
            history.popleft()

        if len(history) >= max_requests:
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests. Please try again later."},
            )

        history.append(now)

    return await call_next(request)


# 3. WORKLOAD DATA STRUCTURE

class Workload(BaseModel):
    provider: str = Field(min_length=1, max_length=50)
    model: str = Field(min_length=1, max_length=150)
    requests: int = Field(gt=0, le=100_000_000)
    inputTokens: int = Field(ge=0, le=10_000_000)
    outputTokens: int = Field(ge=0, le=10_000_000)
    taskType: str = Field(min_length=1, max_length=50)
    quality: str = Field(min_length=1, max_length=30)
    repeatedInput: int = Field(ge=0, le=100)
    batchProcessing: str = Field(min_length=1, max_length=100)
    batchEligiblePercentage: int = Field(default=0, ge=0, le=100)



# 4. MODEL PRICING CATALOG

from decimal import Decimal, ROUND_HALF_UP

PRICING_DATE = "2026-12-23"

MODEL_CATALOG = {
    "gpt-5.4": {
        "provider": "openai",
        "name": "GPT-5.4",
        "input": 2.50,
        "cached_input": 0.25,
        "output": 15.00,
        "tier": "flagship",
        "source": "https://developers.openai.com/api/docs/models/gpt-5.4",
    },
    "gpt-5.2": {
        "provider": "openai",
        "name": "GPT-5.2",
        "input": 1.75,
        "output": 14.00,
        "tier": "small",
        "source": "https://developers.openai.com/api/docs/pricing",
    },
    "claude-opus-4-6": {
        "provider": "anthropic",
        "name": "Claude Opus 4.6",
        "input": 2.50,
        "output": 12.50,
        "tier": "flagship",
        "source": "https://platform.claude.com/docs/en/about-claude/pricing",
    },
    "claude-sonnet-4-6": {
        "provider": "anthropic",
        "name": "Claude Sonnet 4.6",
        "input": 1.50,
        "output": 7.50,
        "tier": "mid",
        "source": "https://platform.claude.com/docs/en/about-claude/pricing",
    },
    "claude-haiku-4-5": {
        "provider": "anthropic",
        "name": "Claude Haiku 4.5",
        "input": 0.50,
        "output": 2.50,
        "tier": "small",
        "source": "https://platform.claude.com/docs/en/about-claude/pricing",
    },
    "gemini-3-flash-preview": {
        "provider": "google",
        "name": "Gemini 3 Flash",
        "input": 0.50,
        "output": 3.00,
        "tier": "mid",
        "source": "https://ai.google.dev/gemini-api/docs/pricing",
    },
    "mistral-large-4": {
        "provider": "mistral",
        "name": "Mistral Large 4",
        "input": 0.70,
        "output": 2.10,
        "tier": "flagship",
        "source": "https://docs.mistral.ai/inference/pricing",
    },
    "mistral-small-4": {
        "provider": "mistral",
        "name": "Mistral Small 4",
        "input": 0.15,
        "output": 0.60,
        "tier": "mid",
        "source": "https://docs.mistral.ai/inference/pricing",
    },
    "ministral-3-3b": {
        "provider": "mistral",
        "name": "Ministral 3 3B",
        "input": 0.10,
        "output": 0.10,
        "tier": "small",
        "source": "https://docs.mistral.ai/inference/pricing",
    },
    "deepseek-v4-pro": {
        "provider": "deepseek",
        "name": "DeepSeek V4 Pro",
        "input": 1.32,
        "output": 3.96,
        "tier": "flagship",
        "source": "https://api-docs.deepseek.com/quick_start/pricing/",
    },
    "deepseek-flash": {
        "provider": "deepseek",
        "name": "DeepSeek Flash",
        "input": 0.30,
        "output": 1.20,
        "tier": "small",
        "source": "https://api-docs.deepseek.com/quick_start/pricing/",
    },
    "openai/gpt-oss-120b": {
        "provider": "groq",
        "name": "GPT OSS 120B",
        "input": 0.33,
        "output": 0.71,
        "tier": "flagship",
        "source": "https://console.groq.com/docs/models",
    },
    "qwen/qwen3.8-27b": {
        "provider": "groq",
        "name": "Qwen 3.8 27B",
        "input": 0.80,
        "output": 4.00,
        "tier": "mid",
        "source": "https://console.groq.com/docs/model/qwen/qwen3.8-27b",
    },
    "openai/gpt-oss-20b": {
        "provider": "groq",
        "name": "GPT OSS 20B",
        "input": 0.17,
        "output": 0.36,
        "tier": "small",
        "source": "https://console.groq.com/docs/models",
    },
    "deepseek-ai/DeepSeek-V4.1-Flash-1214": {
        "provider": "together",
        "name": "DeepSeek V4.1 Flash",
        "input": 0.24,
        "output": 0.96,
        "tier": "small",
        "source": "https://www.together.ai/pricing",
    },
    "MiniMaxAI/MiniMax-M3.1-Flash": {
        "provider": "together",
        "name": "MiniMax M3.1 Flash",
        "input": 0.15,
        "output": 0.60,
        "tier": "small",
        "source": "https://www.together.ai/pricing",
    },
    "inkling-ai/inkling-2-small": {
        "provider": "together",
        "name": "Inkling 2 Small",
        "input": 0.30,
        "output": 1.00,
        "tier": "small",
        "source": "https://www.together.ai/pricing",
    },
}


# 5. COST CALCULATION

def money(value):
    """Round monetary values consistently to four decimal places."""
    return float(
        Decimal(str(value)).quantize(
            Decimal("0.0001"),
            rounding=ROUND_HALF_UP,
        )
    )


def calculate_monthly_cost(workload: Workload):
    pricing = MODEL_CATALOG.get(workload.model)

    if pricing is None:
        raise HTTPException(
            status_code=400,
            detail=f"Pricing is unavailable for model: {workload.model}",
        )

    if pricing["provider"] != workload.provider:
        raise HTTPException(
            status_code=400,
            detail="Selected model does not belong to this provider.",
        )

    requests = Decimal(workload.requests)
    input_tokens = Decimal(workload.inputTokens)
    output_tokens = Decimal(workload.outputTokens)

    input_price = Decimal(str(pricing["input"]))
    output_price = Decimal(str(pricing["output"]))

    input_cost = (
        requests * input_tokens * input_price
        / Decimal("1000000")
    )

    output_cost = (
        requests * output_tokens * output_price
        / Decimal("1000000")
    )

    total_cost = input_cost + output_cost

    return {
        "monthly_cost": money(total_cost),
        "input_cost": money(input_cost),
        "output_cost": money(output_cost),
        "input_price_per_million": float(input_price),
        "output_price_per_million": float(output_price),
        "model_name": pricing["name"],
        "provider": pricing["provider"],
        "pricing_date": PRICING_DATE,
        "pricing_source": pricing["source"],
    }


# Task descriptions
TASK_REQUIREMENTS = {
    "chat": "General conversational tasks",
    "classification": "Classification and structured extraction",
    "summarization": "Summarization tasks",
    "code": "Code generation and programming tasks",
    "rag": "Retrieval-augmented question answering",
    "agentic": "Multi-step reasoning and tool-based tasks",
}


def optimize_workload(workload: Workload):

    tier_rank = {
        "small": 1,
        "mid": 2,
        "flagship": 3,
    }

    quality_rank = {
        "economy": 1,
        "balanced": 2,
        "frontier": 3,
    }

    if workload.taskType not in TASK_REQUIREMENTS:
        raise HTTPException(status_code=400, detail="Invalid task type.")

    if workload.quality not in quality_rank:
        raise HTTPException(status_code=400, detail="Invalid quality requirement.")

    if workload.batchProcessing not in {"yes", "no"}:
        raise HTTPException(status_code=400, detail="Invalid batch processing selection.")

    if not 0 <= workload.repeatedInput <= 100:
        raise HTTPException(status_code=400, detail="Repeated input percentage must be between 0 and 100.")

    if not 0 <= workload.batchEligiblePercentage <= 100:
        raise HTTPException(status_code=400, detail="Batch eligibility must be between 0 and 100.")

    # 1. Original workload cost
    current_result = calculate_monthly_cost(workload)
    current_cost = current_result["monthly_cost"]

    required_tier = quality_rank[workload.quality]

    # 2. Find suitable models
    suitable_models = []

    for model_id, model in MODEL_CATALOG.items():

        if tier_rank[model["tier"]] < required_tier:
            continue

        candidate = workload.model_copy(
            update={
                "model": model_id,
                "provider": model["provider"],
            }
        )

        candidate_result = calculate_monthly_cost(candidate)

        suitable_models.append({
            "id": model_id,
            "name": model["name"],
            "provider": model["provider"],
            "tier": model["tier"],
            "monthly_cost": candidate_result["monthly_cost"],
        })

    if not suitable_models:
        raise HTTPException(
            status_code=400,
            detail="No model meets the selected quality requirement.",
        )

    # 3. Select lowest-cost suitable model
    suitable_models.sort(key=lambda item: item["monthly_cost"])

    selected = suitable_models[0]
    recommended_id = selected["id"]

    optimized_workload = workload.model_copy(
        update={
            "model": recommended_id,
            "provider": selected["provider"],
        }
    )

    optimized_result = calculate_monthly_cost(optimized_workload)
    optimized_model = MODEL_CATALOG[recommended_id]

    base_optimized_cost = optimized_result["monthly_cost"]
    optimized_cost = base_optimized_cost

    reason = (
        f"Selected the lowest-cost {selected['tier']} model "
        f"for {TASK_REQUIREMENTS[workload.taskType]}. "
        "Task-specific performance must be benchmarked."
    )

    # 4. Model savings
    model_savings = money(current_cost - base_optimized_cost)

    # 5. Intelligent request routing
    routing_savings = 0
    routing_percentage = 0
    retained_percentage = 100

    easy_task_types = {
        "chat",
        "classification",
        "summarization",
    }

    if (
        workload.taskType in easy_task_types
        and optimized_model["tier"] != "small"
    ):
        small_models = []

        for model_id, model in MODEL_CATALOG.items():

            if (
                model["provider"] != optimized_model["provider"]
                or model["tier"] != "small"
            ):
                continue

            candidate = workload.model_copy(
                update={
                    "model": model_id,
                    "provider": model["provider"],
                }
            )

            candidate_cost = calculate_monthly_cost(candidate)
            small_models.append(candidate_cost["monthly_cost"])

        if small_models:

            cheapest_small_cost = min(small_models)

            if cheapest_small_cost < base_optimized_cost:

                routing_percentage = 30
                retained_percentage = 70

                routing_savings = money(
                    (base_optimized_cost - cheapest_small_cost)
                    * routing_percentage / 100
                )

                optimized_cost = money(
                    optimized_cost - routing_savings
                )

    # 6. Separate prompt caching scenario
    cache_savings = 0
    cache_scenario_monthly_cost = None

    original_model = MODEL_CATALOG.get(workload.model)

    repeated_tokens = (
        workload.inputTokens * workload.repeatedInput // 100
    )

    if (
        original_model
        and "cached_input" in original_model
        and repeated_tokens >= 1024
    ):
        cache_savings = money(
            workload.requests
            * repeated_tokens
            * (
                original_model["input"]
                - original_model["cached_input"]
            )
            / 1_000_000
        )

        cache_savings = min(
            cache_savings,
            current_result["input_cost"]
        )

        cache_scenario_monthly_cost = money(
            current_cost - cache_savings
        )

    # 7. Separate batch processing scenario
    batch_savings = 0
    batch_scenario_monthly_cost = None

    batch_percentage = workload.batchEligiblePercentage
    batch_discount_percentage = 50

    if (
        workload.batchProcessing == "yes"
        and batch_percentage > 0
        and workload.provider == "openai"
    ):
        batch_savings = money(
            current_cost
            * batch_percentage / 100
            * batch_discount_percentage / 100
        )

        batch_scenario_monthly_cost = money(
            current_cost - batch_savings
        )

    # 8. No assumed capacity discount
    capacity_savings = 0

    # 9. Final recommended model cost
    optimized_cost = money(optimized_cost)

    monthly_savings = money(current_cost - optimized_cost)
    annual_savings = money(monthly_savings * 12)

    # 10. Top three suitable models
    top_three = suitable_models[:3]

    # 11. Return complete results
    return {
        "current_model": current_result["model_name"],
        "recommended_model": optimized_result["model_name"],

        "current_monthly_cost": current_cost,
        "optimized_monthly_cost": optimized_cost,

        "monthly_savings": monthly_savings,
        "annual_savings": annual_savings,

               "model_savings": model_savings,
        "routing_savings": routing_savings,
        "routing_percentage": routing_percentage,
        "cache_savings": cache_savings,
        "cache_scenario_monthly_cost": cache_scenario_monthly_cost,

        "batch_savings": batch_savings,
        "batch_scenario_monthly_cost": batch_scenario_monthly_cost,
        "batch_eligible_percentage": batch_percentage,
        "batch_discount_percentage": (
            batch_discount_percentage if batch_savings > 0 else 0
        ),

        "capacity_savings": capacity_savings,
        "capacity_discount_percentage": 0,

        "reason": reason,
        "top_three_models": top_three,

        "calculation_details": {
            "original_input_cost": current_result["input_cost"],
            "original_output_cost": current_result["output_cost"],
            "recommended_base_cost": base_optimized_cost,
            "routing_savings": routing_savings,
            "cache_savings": cache_savings,
"cache_scenario_monthly_cost": cache_scenario_monthly_cost,
"batch_savings": batch_savings,
            "batch_scenario_monthly_cost": batch_scenario_monthly_cost,
            "capacity_savings": capacity_savings,
            "final_optimized_cost": optimized_cost,
            "pricing_date": PRICING_DATE,
        },
    }




    # 7. Assumed committed-use discount.
    capacity_discount = 0.20

    capacity_savings = round(
        optimized_cost * capacity_discount,
        4,
    )

    optimized_cost = round(
        max(0, optimized_cost - capacity_savings),
        4,
    )

    # 8. Final savings.
    optimized_cost = round(max(0, optimized_cost), 4)

    monthly_savings = round(
        max(0, current_cost - optimized_cost),
        4,
    )

    annual_savings = round(
        monthly_savings * 12,
        4,
    )

    # 9. Top three model alternatives.
    top_three = sorted(
        suitable_models,
        key=lambda item: item["monthly_cost"],
    )[:3]

    if workload.quality == "frontier":
        top_three = [
            item
            for item in suitable_models
            if item["id"] == workload.model
        ][:3]

    # 10. Return complete optimization results.
    return {
        "current_model": current_result["model_name"],
        "recommended_model": optimized_result["model_name"],
        "current_monthly_cost": current_cost,
        "optimized_monthly_cost": optimized_cost,
        "monthly_savings": monthly_savings,
        "annual_savings": annual_savings,
        "model_savings": model_savings,
        "routing_savings": routing_savings,
        "routing_percentage": routing_percentage,
        "cache_savings": cache_savings,
        "batch_savings": batch_savings,
        "capacity_savings": capacity_savings,
        "capacity_discount_percentage": 20,
        "reason": reason,
        "top_three_models": top_three,
    }
# 7. BASIC ROUTES

@app.get("/")
def home():
    return {"message": "Welcome to Meterline API"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/models")
def get_models():
    return {
        "pricing_date": PRICING_DATE,
        "providers": sorted({
            model["provider"]
            for model in MODEL_CATALOG.values()
        }),
        "models": [
            {"id": model_id, **details}
            for model_id, details in MODEL_CATALOG.items()
        ],
    }


# 8. WORKLOAD API

@app.post("/workloads")
def create_workload(validated_data: Workload):
    if validated_data.quality not in {
        "frontier", "balanced", "economy"
    }:
        raise HTTPException(
            status_code=400,
            detail="Invalid quality requirement.",
        )

    if validated_data.batchProcessing not in {"yes", "no"}:
        raise HTTPException(
            status_code=400,
            detail="Invalid batch processing selection.",
        )

    result = calculate_monthly_cost(validated_data)
    optimization = optimize_workload(validated_data)

    return {
        "message": "Workload received successfully",
        **result,
        "optimization": optimization,
        "workload": validated_data,
    }


# 9. SQLITE DATABASE

DATABASE_PATH = Path(__file__).with_name("meterline.db")


def get_db():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_db() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS reports (
                id TEXT PRIMARY KEY,
                report_data TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                phone TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                company TEXT,
                role TEXT,
                spend_band TEXT,
                report_id TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


initialize_database()


# 9A. OPTIONAL ACCOUNT ACCESS
# Passwords are PBKDF2-hashed; the signed token is an optional account session.
AUTH_SECRET = os.getenv("METERLINE_AUTH_SECRET", "").encode() or os.urandom(32)


def password_hash(password: str) -> str:
    salt = os.urandom(16)
    derived = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
    return base64.urlsafe_b64encode(salt).decode() + "." + base64.urlsafe_b64encode(derived).decode()


def verify_password(password: str, stored: str) -> bool:
    try:
        salt_text, hash_text = stored.split(".", 1)
        salt = base64.urlsafe_b64decode(salt_text.encode())
        expected = base64.urlsafe_b64decode(hash_text.encode())
        actual = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 310_000)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def make_session(user_id: str) -> str:
    payload = base64.urlsafe_b64encode(json.dumps({"sub": user_id, "exp": int(time.time()) + 60 * 60 * 24 * 7}).encode()).decode().rstrip("=")
    signature = hmac.new(AUTH_SECRET, payload.encode(), hashlib.sha256).hexdigest()
    return payload + "." + signature


class RegisterRequest(BaseModel):
    name: str = Field(min_length=4, max_length=60)
    email: str = Field(min_length=5, max_length=254)
    phone: str = Field(pattern=r"^\d{10}$")
    password: str = Field(min_length=8, max_length=128)


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=1, max_length=128)


def validate_account_name(name: str):
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9 ]{3,59}", name.strip()):
        raise HTTPException(status_code=422, detail="Name must start with a letter and contain at least 4 letters or numbers.")


def validate_account_email(email: str):
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]{2,}", email.strip()):
        raise HTTPException(status_code=422, detail="Enter a valid email address.")


def validate_account_password(password: str):
    if not (re.search(r"[A-Z]", password) and re.search(r"[a-z]", password) and re.search(r"\d", password) and re.search(r"[^A-Za-z0-9]", password)):
        raise HTTPException(status_code=422, detail="Password needs uppercase, lowercase, number, and special character.")


@app.post("/auth/register")
def register_account(data: RegisterRequest):
    validate_account_name(data.name)
    validate_account_email(data.email)
    validate_account_password(data.password)
    user_id = str(uuid.uuid4())
    try:
        with get_db() as connection:
            connection.execute(
                "INSERT INTO users (id, name, email, phone, password_hash) VALUES (?, ?, ?, ?, ?)",
                (user_id, data.name.strip(), data.email.strip().lower(), data.phone, password_hash(data.password)),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    return {"token": make_session(user_id), "user": {"id": user_id, "name": data.name.strip(), "email": data.email.strip().lower()}}


@app.post("/auth/login")
def login_account(data: LoginRequest):
    validate_account_email(data.email)
    with get_db() as connection:
        user = connection.execute("SELECT id, name, email, password_hash FROM users WHERE email = ?", (data.email.strip().lower(),)).fetchone()
    if not user or not verify_password(data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Email or password is incorrect.")
    return {"token": make_session(user["id"]), "user": {"id": user["id"], "name": user["name"], "email": user["email"]}}


# 10. SHAREABLE REPORTS

class ReportRequest(BaseModel):
    results: dict
    workloads: list[dict] = Field(min_length=1, max_length=50)


@app.post("/reports")
def create_report(data: ReportRequest):
    report_id = str(uuid.uuid4())

    public_data = {
        "results": data.results,
        "workloads": data.workloads,
    }

    with get_db() as connection:
        connection.execute(
            """
            INSERT INTO reports (id, report_data)
            VALUES (?, ?)
            """,
            (report_id, json.dumps(public_data)),
        )

    return {
        "message": "Report created successfully",
        "report_id": report_id,
        "share_url": f"/reports/{report_id}",
    }


@app.get("/reports/{report_id}/og.svg")
def get_report_og_image(report_id: str):
    try:
        uuid.UUID(report_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid report ID.")
    with get_db() as connection:
        report = connection.execute("SELECT report_data FROM reports WHERE id = ?", (report_id,)).fetchone()
    if report is None:
        raise HTTPException(status_code=404, detail="Report not found.")
    data = json.loads(report["report_data"])
    results = data.get("results", {})
    try:
        savings = float(results.get("monthlySavings", results.get("monthly_savings", 0)) or 0)
    except (TypeError, ValueError):
        savings = 0.0
    savings_text = html.escape(f"${savings:,.0f}")
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
      <defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#17213d"/><stop offset="1" stop-color="#40358f"/></linearGradient></defs>
      <rect width="1200" height="630" fill="url(#bg)"/><circle cx="1040" cy="100" r="240" fill="#8a7cff" opacity=".13"/><circle cx="80" cy="620" r="300" fill="#48c9a0" opacity=".09"/>
      <text x="90" y="120" fill="#b9b2ff" font-family="Arial,sans-serif" font-size="30" font-weight="700">METERLINE</text>
      <text x="90" y="250" fill="#ffffff" font-family="Arial,sans-serif" font-size="34">Potential monthly AI savings</text>
      <text x="90" y="410" fill="#ffffff" font-family="Arial,sans-serif" font-size="112" font-weight="700">{savings_text}</text>
      <text x="90" y="500" fill="#d4d2f7" font-family="Arial,sans-serif" font-size="27">A clearer view of your LLM costs</text>
    </svg>'''
    return Response(content=svg, media_type="image/svg+xml", headers={"Cache-Control": "public, max-age=3600"})


@app.get("/reports/{report_id}", response_class=HTMLResponse)
def get_shared_report(report_id: str, request: Request):
    try:
        uuid.UUID(report_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid report ID.",
        )

    with get_db() as connection:
        report = connection.execute(
            """
            SELECT report_data, created_at
            FROM reports
            WHERE id = ?
            """,
            (report_id,),
        ).fetchone()

    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Report not found.",
        )

    data = json.loads(report["report_data"])
    results = data.get("results", {})
    workloads = data.get("workloads", [])

    def money(value):
        try:
            return f"${float(value):,.2f}"
        except (ValueError, TypeError):
            return "$0.00"

    current = money(results.get("current", 0))
    optimized = money(results.get("optimized", 0))
    monthly_savings = money(results.get("monthlySavings", 0))
    annual_savings = money(results.get("annualSavings", 0))

    savings_value = float(results.get("monthlySavings", 0) or 0)
    current_value = float(results.get("current", 0) or 0)

    savings_percentage = (
        (savings_value / current_value) * 100
        if current_value > 0 else 0
    )

    savings_percentage = max(0, min(100, savings_percentage))

    safe_report_id = html.escape(report_id)
    safe_created_at = html.escape(str(report["created_at"]))

    workload_cards = ""

    for index, workload in enumerate(workloads, start=1):
        model = html.escape(str(workload.get("model", "Not specified")))
        provider = html.escape(str(workload.get("provider", "Not specified")))
        task = html.escape(str(workload.get("taskType", "Not specified")))

        workload_cards += f"""
        <div class="workload">
            <div>
                <span class="eyebrow">WORKLOAD {index:02d}</span>
                <h3>{model}</h3>
                <p>{provider.title()} · {task.title()}</p>
            </div>
            <div class="workload-volume">
                <span>{int(workload.get("requests", 0)):,}</span>
                <small>monthly requests</small>
            </div>
        </div>
        """

    breakdown_items = [
    ("Model Optimization", results.get("modelSavings", results.get("model_savings", 0))),
    ("Request Routing", results.get("routingSavings", results.get("routing_savings", 0))),
    ("Prompt Caching", results.get("cacheSavings", results.get("cache_savings", 0))),
    ("Batch Processing", results.get("batchSavings", results.get("batch_savings", 0))),
    ("Meterline Capacity", results.get("capacitySavings", results.get("capacity_savings", 0))),
]

    breakdown_html = ""

    max_saving = max(
        [float(item[1] or 0) for item in breakdown_items] + [1]
    )

    for label, value in breakdown_items:
        amount = float(value or 0)
        width = max(0, min(100, amount / max_saving * 100))
        safe_label = html.escape(str(label), quote=True)

        breakdown_html += f"""
        <div class="breakdown-item">
            <div class="breakdown-heading">
                <span>{safe_label}</span>
                <strong>{money(amount)}</strong>
            </div>
            <div class="bar-track">
                <div class="bar-fill" style="width:{width:.2f}%"></div>
            </div>
        </div>
        """

    safe_title = "AI Cost Optimization Report | Meterline"
    og_image_url = f"{str(request.base_url).rstrip('/')}/reports/{safe_report_id}/og.svg"
    safe_description = (
        f"Monthly AI cost savings of {monthly_savings}. "
        "View this Meterline optimization report."
    )

    page = f"""
    <!DOCTYPE html>
    <html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">

    <title>{safe_title}</title>
    <meta name="description" content="{html.escape(safe_description)}">

    <meta property="og:type" content="website">
    <meta property="og:title" content="{safe_title}">
    <meta property="og:description" content="{html.escape(safe_description)}">
    <meta property="og:site_name" content="Meterline">
    <meta property="og:image" content="{html.escape(og_image_url, quote=True)}">
    <meta property="og:image:alt" content="Meterline AI Cost Optimization Dashboard">

    <meta name="twitter:card" content="summary_large_image">
    <meta name="twitter:title" content="{safe_title}">
    <meta name="twitter:description" content="{html.escape(safe_description)}">
    <meta name="twitter:image" content="{html.escape(og_image_url, quote=True)}">

    <meta name="robots" content="noindex, nofollow">
</head>
        <style>
            * {{
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }}

            body {{
                font-family: Inter, Arial, sans-serif;
                background: #f5f7fb;
                color: #172033;
                line-height: 1.6;
            }}

            .container {{
                width: min(960px, 92%);
                margin: 45px auto;
            }}

            .header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 35px;
            }}

            .brand {{
                font-size: 25px;
                font-weight: 800;
                letter-spacing: -1px;
            }}

            .brand span {{
                color: #4768ed;
            }}

            .report-label {{
                background: #e9edff;
                color: #405bd0;
                padding: 7px 13px;
                border-radius: 30px;
                font-size: 12px;
                font-weight: 700;
            }}

            .hero {{
                background: #111d38;
                color: white;
                padding: 42px;
                border-radius: 22px;
                margin-bottom: 24px;
            }}

            .eyebrow {{
                font-size: 11px;
                letter-spacing: 1.5px;
                color: #7f96f9;
                font-weight: 800;
            }}

            .hero h1 {{
                font-size: clamp(28px, 5vw, 42px);
                line-height: 1.2;
                margin: 12px 0;
            }}

            .hero p {{
                color: #c3cce0;
                max-width: 600px;
            }}

            .metrics {{
                display: grid;
                grid-template-columns: repeat(2, 1fr);
                gap: 16px;
                margin-bottom: 24px;
            }}

            .metric, .panel {{
                background: white;
                padding: 25px;
                border: 1px solid #e8ebf2;
                border-radius: 16px;
            }}

            .metric span {{
                color: #68738a;
                font-size: 13px;
            }}

            .metric h2 {{
                font-size: clamp(24px, 4vw, 32px);
                margin-top: 8px;
                letter-spacing: -1px;
            }}

            .green {{
                color: #13865b;
            }}

            .panel {{
                margin-bottom: 22px;
            }}

            .panel h2 {{
                font-size: 20px;
                margin-bottom: 20px;
            }}

            .progress-track {{
                height: 12px;
                background: #e9edf5;
                border-radius: 20px;
                overflow: hidden;
                margin: 15px 0 8px;
            }}

            .progress-fill {{
                height: 100%;
                background: #3e68ed;
                border-radius: 20px;
            }}

            .muted {{
                color: #738097;
                font-size: 13px;
            }}

            .breakdown-item {{
                margin-bottom: 20px;
            }}

            .breakdown-heading {{
                display: flex;
                justify-content: space-between;
                gap: 12px;
                margin-bottom: 8px;
                font-size: 14px;
            }}

            .bar-track {{
                height: 9px;
                background: #edf0f6;
                border-radius: 20px;
                overflow: hidden;
            }}

            .bar-fill {{
                height: 100%;
                background: #4768ed;
                border-radius: 20px;
            }}

            .workload {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                gap: 15px;
                padding: 18px 0;
                border-bottom: 1px solid #edf0f5;
            }}

            .workload:last-child {{
                border-bottom: 0;
            }}

            .workload h3 {{
                font-size: 16px;
            }}

            .workload p {{
                color: #738097;
                font-size: 13px;
            }}

            .workload-volume {{
                text-align: right;
            }}

            .workload-volume span {{
                display: block;
                font-weight: 700;
            }}

            .workload-volume small {{
                color: #738097;
            }}

            .footer {{
                text-align: center;
                color: #8993a6;
                font-size: 12px;
                padding: 25px 0;
            }}

            @media (max-width: 600px) {{
                .container {{
                    margin: 22px auto;
                }}

                .hero {{
                    padding: 27px;
                }}

                .metrics {{
                    grid-template-columns: 1fr;
                }}

                .header {{
                    align-items: flex-start;
                    gap: 12px;
                }}

                .workload {{
                    align-items: flex-start;
                }}
            }}
        </style>
    </head>

    <body>
        <main class="container">
            <header class="header">
                <div class="brand">meterline<span>.</span></div>
                <span class="report-label">OPTIMIZATION REPORT</span>
            </header>

            <section class="hero">
                <span class="eyebrow">YOUR AI SPEND ANALYSIS</span>
                <h1>Make your AI spending more efficient.</h1>
                <p>
                    Your workload analysis is complete.
                    Here is a summary of the estimated optimization opportunities.
                </p>
            </section>

            <section class="metrics">
                <div class="metric">
                    <span>Current monthly cost</span>
                    <h2>{current}</h2>
                </div>

                <div class="metric">
                    <span>Optimized monthly cost</span>
                    <h2>{optimized}</h2>
                </div>

                <div class="metric">
                    <span>Estimated monthly savings</span>
                    <h2 class="green">{monthly_savings}</h2>
                </div>

                <div class="metric">
                    <span>Estimated annual savings</span>
                    <h2 class="green">{annual_savings}</h2>
                </div>
            </section>

            <section class="panel">
                <h2>Potential cost reduction</h2>
                <strong class="green">{savings_percentage:.1f}% estimated savings</strong>
                <div class="progress-track">
                    <div class="progress-fill"
                         style="width:{savings_percentage:.2f}%"></div>
                </div>
                <p class="muted">
                    Based on the submitted workload and the pricing assumptions
                    used during this analysis.
                </p>
            </section>

            <section class="panel">
                <h2>Savings breakdown</h2>
                {breakdown_html}
                <p class="muted">
                    Savings are estimates. Actual results depend on provider pricing,
                    usage patterns, model availability and eligibility.
                </p>
            </section>

            <section class="panel">
                <h2>Analyzed workloads</h2>
                {workload_cards}
            </section>

            <p class="footer">
                Report ID: {safe_report_id}<br>
                Generated: {safe_created_at}<br>
                Powered by Meterline · LLM Cost Optimization
            </p>
        </main>
    </body>
    </html>
    """

    return HTMLResponse(content=page)


# 11. LEAD CAPTURE

class LeadRequest(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    company: str | None = Field(default=None, max_length=150)
    role: str | None = Field(default=None, max_length=100)
    spend_band: str | None = Field(default=None, max_length=50)
    report_id: str | None = None

lead_submission_times = {}
LEAD_RATE_LIMIT = 5
LEAD_RATE_WINDOW = 3600


@app.post("/leads")
def create_lead(lead: LeadRequest, request: Request):
    email = lead.email.strip()

    if len(email) > 254:
        raise HTTPException(status_code=400, detail="Email is too long.")

    if lead.company and len(lead.company) > 150:
        raise HTTPException(status_code=400, detail="Company name is too long.")

    if lead.role and len(lead.role) > 100:
        raise HTTPException(status_code=400, detail="Role is too long.")

    if "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(
            status_code=400,
            detail="Please enter a valid email address.",
        )
    client_ip = request.client.host if request.client else "unknown"
    current_time = time.time()

    submissions = lead_submission_times.get(client_ip, [])

    submissions = [
        timestamp for timestamp in submissions
        if current_time - timestamp < LEAD_RATE_WINDOW
    ]

    if len(submissions) >= LEAD_RATE_LIMIT:
        raise HTTPException(
            status_code=429,
            detail="Too many submissions. Please try again later.",
        )

    submissions.append(current_time)
    lead_submission_times[client_ip] = submissions


    if lead.report_id:
        try:
            uuid.UUID(lead.report_id)
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid report ID.",
            )

        with get_db() as connection:
            report = connection.execute(
                "SELECT id FROM reports WHERE id = ?",
                (lead.report_id,),
            ).fetchone()

        if report is None:
            raise HTTPException(
                status_code=404,
                detail="Associated report not found.",
            )

    with get_db() as connection:
        cursor = connection.execute(
            """
            INSERT INTO leads
            (email, company, role, spend_band, report_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                email,
                lead.company,
                lead.role,
                lead.spend_band,
                lead.report_id,
            ),
        )

    email_sent = False
    email_note = "Lead saved. Email delivery is not configured."
    resend_key = os.getenv("RESEND_API_KEY")
    if resend_key and lead.report_id:
        try:
            import urllib.request
            public_url = os.getenv("PUBLIC_APP_URL", "http://127.0.0.1:8001").rstrip("/")
            payload = json.dumps({
                "from": os.getenv("RESEND_FROM_EMAIL", "Meterline <onboarding@resend.dev>"),
                "to": [email],
                "subject": "Your Meterline cost report",
                "html": f'<p>Your Meterline report is ready.</p><p><a href="{public_url}/reports/{lead.report_id}">View your report</a></p>',
            }).encode("utf-8")
            mail_request = urllib.request.Request(
                "https://api.resend.com/emails", data=payload,
                headers={"Authorization": f"Bearer {resend_key}", "Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(mail_request, timeout=8) as mail_response:
                email_sent = 200 <= mail_response.status < 300
            email_note = "Lead saved and report email sent." if email_sent else "Lead saved; email delivery was not confirmed."
        except Exception:
            email_note = "Lead saved, but email delivery failed. The report link is still available on screen."

    return {
        "message": email_note,
        "lead_id": cursor.lastrowid,
        "email_sent": email_sent,
    }









# 12. ADMIN DASHBOARD

import csv
import io
from fastapi.security import HTTPBasic, HTTPBasicCredentials


admin_security = HTTPBasic(auto_error=False)


def read_admin_setting(setting_name: str, default: str = "") -> str:
    """Read an admin setting from the process environment or backend/.env."""
    setting_value = os.getenv(setting_name)

    if setting_value:
        return setting_value

    env_file = Path(__file__).with_name(".env")

    if not env_file.exists():
        return default

    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()

        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)

        if key.strip() == setting_name:
            return value.strip().strip("\"'")

    return default


def verify_admin(
    credentials: HTTPBasicCredentials | None = Depends(admin_security),
):
    """Protect every admin page and admin API with HTTP Basic authentication."""
    admin_username = read_admin_setting("METERLINE_ADMIN_USERNAME", "admin")
    admin_password = read_admin_setting(
        "METERLINE_ADMIN_PASSWORD",
        "MeterlineAdmin2026",
    )

    if (
        credentials is None
        or not hmac.compare_digest(credentials.username, admin_username)
        or not hmac.compare_digest(credentials.password, admin_password)
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid admin credentials.",
            headers={"WWW-Authenticate": "Basic"},
        )

    return True


def get_all_leads():
    """Return contact submissions in newest-first order."""
    with get_db() as connection:
        return connection.execute(
            """
            SELECT id, email, company, role, spend_band, report_id, created_at
            FROM leads
            ORDER BY created_at DESC, id DESC
            """
        ).fetchall()


def escape_dashboard_value(value) -> str:
    """Safely display database values inside the admin HTML page."""
    return html.escape(str(value if value is not None else "—"))


@app.get("/admin", response_class=HTMLResponse)
def admin_dashboard(authenticated: bool = Depends(verify_admin)):
    leads = get_all_leads()

    rows = []

    for lead in leads:
        lead_id = int(lead["id"])
        email = escape_dashboard_value(lead["email"])
        company = escape_dashboard_value(lead["company"])
        role = escape_dashboard_value(lead["role"])
        spend = escape_dashboard_value(lead["spend_band"])
        created_at = escape_dashboard_value(lead["created_at"])

        rows.append(
            f"""
            <tr data-search="{html.escape(
                ' '.join(str(lead[key] or '') for key in
                         ('email', 'company', 'role', 'spend_band')).lower(),
                quote=True
            )}">
                <td class="id-cell">#{lead_id}</td>
                <td><strong>{email}</strong></td>
                <td>{company}</td>
                <td>{role}</td>
                <td><span class="spend-tag">{spend}</span></td>
                <td>{created_at}</td>
                <td>
                    <button class="view-button"
                            type="button"
                            onclick="showLeadDetails({lead_id})">
                        View details
                    </button>
                </td>
            </tr>
            """
        )

    table_rows = "".join(rows) or """
        <tr>
            <td colspan="7" class="empty-state">
                <strong>No contact submissions yet</strong>
                <span>New submissions will appear here.</span>
            </td>
        </tr>
    """

    linked_reports = sum(1 for lead in leads if lead["report_id"])
    unique_companies = len({
        str(lead["company"]).strip().lower()
        for lead in leads
        if lead["company"] and str(lead["company"]).strip()
    })

    page = f"""
    <!doctype html>
    <html lang="en">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Meterline | Admin</title>
        <style>
            :root {{
                color-scheme: light;
                font-family: Inter, ui-sans-serif, system-ui, -apple-system,
                    BlinkMacSystemFont, "Segoe UI", sans-serif;
                color: #172033;
                background: #f5f7fb;
            }}
            * {{ box-sizing: border-box; }}
            body {{ margin: 0; min-width: 320px; }}
            .topbar {{
                display: flex; align-items: center; justify-content: space-between;
                gap: 16px; padding: 20px clamp(18px, 5vw, 64px);
                background: #fff; border-bottom: 1px solid #e8edf5;
            }}
            .brand {{ font-size: 20px; font-weight: 750; letter-spacing: -.5px; }}
            .brand span {{ color: #5369e8; }}
            .admin-label {{ color: #64748b; font-size: 13px; }}
            main {{ width: min(1240px, calc(100% - 36px)); margin: 38px auto; }}
            .heading {{
                display: flex; align-items: flex-end; justify-content: space-between;
                flex-wrap: wrap; gap: 16px; margin-bottom: 25px;
            }}
            h1 {{ margin: 0 0 7px; font-size: clamp(25px, 4vw, 32px); letter-spacing: -1px; }}
            .subtitle {{ margin: 0; color: #718096; font-size: 14px; }}
            .download {{
                display: inline-flex; align-items: center; justify-content: center;
                min-height: 42px; padding: 0 16px; border-radius: 9px;
                background: #5369e8; color: #fff; text-decoration: none;
                font-size: 13px; font-weight: 650;
            }}
            .download:hover {{ background: #4055d1; }}
            .stats {{
                display: grid; grid-template-columns: repeat(3, minmax(0, 1fr));
                gap: 16px; margin-bottom: 22px;
            }}
            .stat, .panel {{
                background: #fff; border: 1px solid #e8edf5;
                border-radius: 14px; box-shadow: 0 4px 18px rgba(25, 42, 70, .035);
            }}
            .stat {{ padding: 21px 23px; }}
            .stat-label {{ color: #718096; font-size: 13px; }}
            .stat-value {{ display: block; margin-top: 8px; font-size: 30px; font-weight: 750; }}
            .panel {{ overflow: hidden; }}
            .panel-heading {{
                display: flex; justify-content: space-between; align-items: center;
                gap: 14px; padding: 21px 23px; border-bottom: 1px solid #edf0f5;
            }}
            h2 {{ margin: 0; font-size: 17px; }}
            .result-count {{ color: #718096; font-size: 12px; }}
            .toolbar {{ padding: 16px 23px; }}
            .search {{
                width: min(100%, 380px); height: 41px; padding: 0 13px;
                border: 1px solid #dfe5ef; border-radius: 8px; outline: none;
                font: inherit; font-size: 13px;
            }}
            .search:focus {{ border-color: #5369e8; box-shadow: 0 0 0 3px #5369e81a; }}
            .table-wrap {{ overflow-x: auto; }}
            table {{ width: 100%; border-collapse: collapse; white-space: nowrap; }}
            th {{
                padding: 13px 18px; background: #fafbfe; color: #718096;
                text-align: left; font-size: 11px; font-weight: 700;
                text-transform: uppercase; letter-spacing: .55px;
            }}
            td {{ padding: 16px 18px; border-top: 1px solid #eff2f6; font-size: 13px; }}
            .id-cell {{ color: #718096; }}
            .spend-tag {{
                display: inline-block; padding: 5px 9px; border-radius: 20px;
                background: #eef1ff; color: #465bd4; font-size: 11px; font-weight: 650;
            }}
            .view-button {{
                border: 0; background: transparent; color: #5369e8;
                font: inherit; font-size: 12px; font-weight: 700; cursor: pointer;
            }}
            .view-button:hover {{ text-decoration: underline; }}
            .empty-state {{ padding: 45px 18px; text-align: center; color: #64748b; }}
            .empty-state strong, .empty-state span {{ display: block; }}
            .empty-state span {{ margin-top: 7px; font-size: 12px; }}
            .modal-backdrop {{
                position: fixed; inset: 0; display: none; align-items: center;
                justify-content: center; padding: 18px; background: #11182788;
                z-index: 10;
            }}
            .modal {{
                width: min(540px, 100%); max-height: 85vh; overflow: auto;
                padding: 24px; border-radius: 14px; background: #fff;
                box-shadow: 0 20px 60px #0003;
            }}
            .modal-top {{
                display: flex; justify-content: space-between; align-items: center;
                gap: 12px; margin-bottom: 18px;
            }}
            .modal-top h2 {{ font-size: 19px; }}
            .close-button {{
                width: 32px; height: 32px; border: 0; border-radius: 8px;
                background: #f1f4f9; cursor: pointer; font-size: 18px;
            }}
            .detail-list {{ display: grid; gap: 13px; }}
            .detail-item {{ padding-bottom: 12px; border-bottom: 1px solid #edf0f5; }}
            .detail-item span {{ display: block; color: #718096; font-size: 11px; }}
            .detail-item strong {{ display: block; margin-top: 5px; font-size: 14px; overflow-wrap: anywhere; }}
            .error-message {{ color: #b42318; font-size: 13px; }}
            @media (max-width: 680px) {{
                main {{ margin: 25px auto; }}
                .stats {{ grid-template-columns: 1fr; gap: 10px; }}
                .stat {{ padding: 16px 18px; }}
                .stat-value {{ font-size: 25px; }}
                .panel-heading {{ padding: 17px; }}
                .toolbar {{ padding: 13px 17px; }}
            }}
        </style>
    </head>
    <body>
        <header class="topbar">
            <div class="brand">meterline<span>.</span></div>
            <div class="admin-label">Admin dashboard</div>
        </header>

        <main>
            <section class="heading">
                <div>
                    <h1>Contact submissions</h1>
                    <p class="subtitle">Review and manage people who contacted Meterline.</p>
                </div>
                <a class="download" href="/admin/api/leads/export.csv">Download CSV</a>
            </section>

            <section class="stats">
                <article class="stat">
                    <span class="stat-label">Total submissions</span>
                    <strong class="stat-value">{len(leads)}</strong>
                </article>
                <article class="stat">
                    <span class="stat-label">Companies represented</span>
                    <strong class="stat-value">{unique_companies}</strong>
                </article>
                <article class="stat">
                    <span class="stat-label">Linked reports</span>
                    <strong class="stat-value">{linked_reports}</strong>
                </article>
            </section>

            <section class="panel">
                <div class="panel-heading">
                    <h2>All submissions</h2>
                    <span class="result-count" id="resultCount">{len(leads)} records</span>
                </div>
                <div class="toolbar">
                    <input class="search" id="leadSearch" type="search"
                           placeholder="Search email, company, role or spend..."
                           aria-label="Search contact submissions">
                </div>
                <div class="table-wrap">
                    <table>
                        <thead>
                            <tr>
                                <th>ID</th><th>Email</th><th>Company</th>
                                <th>Role</th><th>Monthly spend</th>
                                <th>Submitted</th><th></th>
                            </tr>
                        </thead>
                        <tbody id="leadRows">{table_rows}</tbody>
                    </table>
                </div>
            </section>
        </main>

        <div class="modal-backdrop" id="detailsBackdrop" role="dialog"
             aria-modal="true" aria-labelledby="detailsTitle">
            <section class="modal">
                <div class="modal-top">
                    <h2 id="detailsTitle">Submission details</h2>
                    <button class="close-button" type="button"
                            onclick="closeLeadDetails()" aria-label="Close">×</button>
                </div>
                <div id="detailsContent" class="detail-list">Loading...</div>
            </section>
        </div>

        <script>
            const searchInput = document.getElementById("leadSearch");
            const leadRows = Array.from(document.querySelectorAll("#leadRows tr[data-search]"));
            const resultCount = document.getElementById("resultCount");

            searchInput.addEventListener("input", () => {{
                const searchText = searchInput.value.trim().toLowerCase();
                let visibleCount = 0;

                leadRows.forEach((row) => {{
                    const matches = row.dataset.search.includes(searchText);
                    row.hidden = !matches;
                    if (matches) visibleCount += 1;
                }});

                resultCount.textContent = `${{visibleCount}} records`;
            }});

            function addDetail(label, value) {{
                const item = document.createElement("div");
                item.className = "detail-item";

                const labelElement = document.createElement("span");
                labelElement.textContent = label;

                const valueElement = document.createElement("strong");
                valueElement.textContent = value || "—";

                item.append(labelElement, valueElement);
                return item;
            }}

            async function showLeadDetails(leadId) {{
                const backdrop = document.getElementById("detailsBackdrop");
                const content = document.getElementById("detailsContent");

                content.textContent = "Loading submission...";
                backdrop.style.display = "flex";

                try {{
                    const response = await fetch(`/admin/api/leads/${{leadId}}`);

                    if (!response.ok) {{
                        throw new Error("Unable to load this submission.");
                    }}

                    const lead = await response.json();
                    content.replaceChildren(
                        addDetail("Email", lead.email),
                        addDetail("Company", lead.company),
                        addDetail("Role", lead.role),
                        addDetail("Monthly spend", lead.spend_band),
                        addDetail("Report ID", lead.report_id),
                        addDetail("Submitted", lead.created_at)
                    );
                }} catch (error) {{
                    content.textContent = error.message;
                    content.className = "error-message";
                }}
            }}

            function closeLeadDetails() {{
                document.getElementById("detailsBackdrop").style.display = "none";
            }}

            document.getElementById("detailsBackdrop").addEventListener("click", (event) => {{
                if (event.target.id === "detailsBackdrop") closeLeadDetails();
            }});
        </script>
    </body>
    </html>
    """

    return HTMLResponse(content=page)


@app.get("/admin/api/leads")
def admin_get_leads(authenticated: bool = Depends(verify_admin)):
    return [dict(lead) for lead in get_all_leads()]


@app.get("/admin/api/leads/export.csv")
def admin_export_leads(authenticated: bool = Depends(verify_admin)):
    leads = get_all_leads()
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "Email",
        "Company",
        "Role",
        "Monthly Spend",
        "Report ID",
        "Created At",
    ])

    for lead in leads:
        writer.writerow([
            lead["id"],
            lead["email"],
            lead["company"],
            lead["role"],
            lead["spend_band"],
            lead["report_id"],
            lead["created_at"],
        ])

    from fastapi.responses import StreamingResponse

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="meterline-leads.csv"'
        },
    )


@app.get("/admin/api/leads/{lead_id}")
def admin_get_lead(
    lead_id: int,
    authenticated: bool = Depends(verify_admin),
):
    with get_db() as connection:
        lead = connection.execute(
            """
            SELECT id, email, company, role, spend_band, report_id, created_at
            FROM leads
            WHERE id = ?
            """,
            (lead_id,),
        ).fetchone()

    if lead is None:
        raise HTTPException(status_code=404, detail="Lead not found.")

    return dict(lead)
