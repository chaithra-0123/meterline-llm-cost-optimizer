
import asyncio
import json
import os
import re
import urllib.error
import urllib.request
import datetime
import sqlite3
from pathlib import Path
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel, Field


router = APIRouter()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
# Reserve a conservative $0.01 budget per request; 500 requests/day is the hard
# ceiling. This is a request-budget guard, not a substitute for provider billing alerts.
DAILY_AI_BUDGET_USD = float(os.getenv("METERLINE_AI_DAILY_BUDGET_USD", "5"))
AI_REQUEST_RESERVE_USD = 0.01
_ai_daily_usage: dict[str, float] = {}


class IntakeRequest(BaseModel):
    description: str = Field(min_length=10, max_length=2000)


class IntakeExtraction(BaseModel):
    monthly_requests: Optional[int] = Field(default=None, ge=1, le=100_000_000)
    avg_input_tokens: Optional[int] = Field(default=None, ge=0, le=10_000_000)
    avg_output_tokens: Optional[int] = Field(default=None, ge=0, le=10_000_000)
    provider: Optional[str] = None
    model: Optional[str] = None
    quality: Optional[str] = None
    task_type: Optional[str] = None
    repeated_input_share: Optional[int] = Field(default=None, ge=0, le=100)
    batch_wait_hours: Optional[float] = Field(default=None, ge=0, le=168)
    batch_eligible_percentage: Optional[int] = Field(default=None, ge=0, le=100)


def get_api_key():
    """Read GEMINI_API_KEY from environment or backend/.env."""
    key = os.getenv("GEMINI_API_KEY")

    if key:
        return key.strip()

    env_path = Path(__file__).with_name(".env")

    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("GEMINI_API_KEY="):
                return line.split("=", 1)[1].strip().strip("\"'")

    return None


def extract_number(patterns, text):
    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return int(match.group(1).replace(",", ""))
    return None


def find_missing_fields(fields):
    return [
        name for name, value in fields.items()
        if value is None
    ]


def parse_workload(description):
    monthly_requests = extract_number([
        r"([\d,]+)\s*(?:monthly\s+)?(?:api\s+)?requests",
        r"([\d,]+)\s*(?:api\s+)?calls",
    ], description)

    input_tokens = extract_number([
        r"([\d,]+)\s*input\s*tokens?",
        r"([\d,]+)\s*tokens?\s*(?:of\s+)?input",
    ], description)

    output_tokens = extract_number([
        r"([\d,]+)\s*output\s*tokens?",
        r"([\d,]+)\s*tokens?\s*(?:of\s+)?output",
    ], description)

    provider = None
    model = None

    model_patterns = [
        ("openai", r"\b(gpt-[a-z0-9.-]+)\b"),
        ("anthropic", r"\b(claude-[a-z0-9.-]+)\b"),
        ("google", r"\b(gemini-[a-z0-9.-]+)\b"),
        ("deepseek", r"\b(deepseek-[a-z0-9.-]+)\b"),
        ("mistral", r"\b(mistral-[a-z0-9.-]+|ministral-[a-z0-9.-]+)\b"),
    ]

    for provider_name, pattern in model_patterns:
        match = re.search(pattern, description, re.IGNORECASE)
        if match:
            provider = provider_name
            model = match.group(1).lower()
            break

    if provider is None:
        provider_names = {
            "openai": "openai",
            "anthropic": "anthropic",
            "google": "google",
            "gemini": "google",
            "deepseek": "deepseek",
            "mistral": "mistral",
            "groq": "groq",
            "together": "together",
        }

        for keyword, name in provider_names.items():
            if keyword in description.lower():
                provider = name
                break

    text = description.lower()

    quality = None
    if "high quality" in text or "frontier" in text:
        quality = "frontier"
    elif "balanced" in text or "medium quality" in text:
        quality = "balanced"
    elif "economy" in text or "low cost" in text:
        quality = "economy"

    repeated_input_share = extract_number([
        r"([\d]+)\s*%\s*(?:repeated|cached)",
        r"(?:repeated|cached)\s*(?:input\s*)?(?:is\s*)?([\d]+)\s*%",
    ], description)

    batch_wait_hours = extract_number([
        r"([\d]+)\s*(?:hours?|hrs?)\s*(?:of\s*)?(?:batch\s*)?wait",
        r"batch\s*(?:wait|processing)\s*(?:of\s*)?([\d]+)\s*hours?",
    ], description)

    batch_eligible_percentage = extract_number([
    r"([\d]+)\s*%\s*(?:batch[- ]eligible|eligible for batch)",
    r"(?:batch[- ]eligible|eligible for batch)\s*(?:is|of)?\s*([\d]+)\s*%",
], description)

    task_type = None
    task_keywords = {
        "coding": ["coding", "code generation", "programming"],
        "customer_support": ["customer support", "support tickets"],
        "summarization": ["summarization", "summarize"],
        "classification": ["classification", "classify"],
        "content_generation": ["content generation", "writing"],
        "data_extraction": ["data extraction", "extract data"],
    }

    for task, keywords in task_keywords.items():
        if any(keyword in text for keyword in keywords):
            task_type = task
            break

    fields = {
        "monthly_requests": monthly_requests,
        "avg_input_tokens": input_tokens,
        "avg_output_tokens": output_tokens,
        "provider": provider,
        "model": model,
        "quality": quality,
        "task_type": task_type,
        "repeated_input_share": repeated_input_share,
        "batch_wait_hours": batch_wait_hours,
        "batch_eligible_percentage": batch_eligible_percentage,
    }

    return {
        **fields,
        "missing_fields": find_missing_fields(fields),
    }


def call_gemini(description, api_key):
    """Call Gemini and validate its structured JSON response."""

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={api_key}"
    )

    schema = {
        "type": "OBJECT",
        "properties": {
            "monthly_requests": {"type": "INTEGER", "nullable": True},
            "avg_input_tokens": {"type": "INTEGER", "nullable": True},
            "avg_output_tokens": {"type": "INTEGER", "nullable": True},
            "provider": {"type": "STRING", "nullable": True},
            "model": {"type": "STRING", "nullable": True},
            "quality": {"type": "STRING", "nullable": True},
            "task_type": {"type": "STRING", "nullable": True},
            "repeated_input_share": {"type": "INTEGER", "nullable": True},
            "batch_wait_hours": {"type": "NUMBER", "nullable": True},
            "batch_eligible_percentage": {"type": "INTEGER", "nullable": True},
        },
        "required": [
            "monthly_requests",
            "avg_input_tokens",
            "avg_output_tokens",
            "provider",
            "model",
            "quality",
            "task_type",
            "repeated_input_share",
            "batch_wait_hours",
            "batch_eligible_percentage",
        ],
    }

    prompt = f"""
Extract workload information from the user's description.

Return only JSON matching the supplied schema.
Do not invent missing values. Use null when information is absent.

Rules:
- monthly_requests means total requests per month.
- avg_input_tokens and avg_output_tokens mean tokens per request.
- provider must be a provider name when identifiable.
- model must be the actual model identifier when identifiable.
- quality must be economy, balanced, or frontier.
- repeated_input_share must be a percentage from 0 to 100.
- batch_wait_hours must be a number of hours.
- task_type should be a short description of the workload.
- batch_eligible_percentage must be a percentage from 0 to 100, or null if not specified.

User description:
{description}
"""

    payload = {
        "contents": [
            {
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0,
            "responseMimeType": "application/json",
            "responseSchema": schema,
        },
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=15) as response:
        result = json.loads(response.read().decode("utf-8"))

    response_text = result["candidates"][0]["content"]["parts"][0]["text"]
    extracted = IntakeExtraction.parse_obj(json.loads(response_text))

    fields = extracted.dict()
    fields["missing_fields"] = find_missing_fields(fields)

    return fields


@router.post("/ai/intake")
async def extract_workload(data: IntakeRequest):
    api_key = get_api_key()

    if api_key:
        today = datetime.date.today().isoformat()
        reserved = _ai_daily_usage.get(today, 0.0)

        if reserved + AI_REQUEST_RESERVE_USD > DAILY_AI_BUDGET_USD:
            return {
                "success": True,
                "mode": "local_fallback",
                "message": "The daily AI budget has been reached. Manual extraction is available; try AI intake tomorrow.",
                "workload": parse_workload(data.description),
            }

        _ai_daily_usage[today] = reserved + AI_REQUEST_RESERVE_USD

        try:
            workload = await asyncio.to_thread(
                call_gemini,
                data.description,
                api_key,
            )

            return {
                "success": True,
                "mode": "gemini",
                "message": "AI extracted the workload. Please review the values.",
                "workload": workload,
            }

        except Exception as e:
            print("GEMINI AI ERROR:", repr(e))

            # Release the reservation when the provider call fails.
            _ai_daily_usage[today] = max(
                0.0,
                _ai_daily_usage.get(today, 0.0) - AI_REQUEST_RESERVE_USD
            )

    workload = parse_workload(data.description)

    return {
        "success": True,
        "mode": "local_fallback",
        "message": "Please review the extracted values before submitting.",
        "workload": workload,
    }
datetime