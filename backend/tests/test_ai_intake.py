
import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

import ai_intake
from main import app

client = TestClient(app)


def test_ai_intake_rejects_short_description():
    response = client.post(
        "/ai/intake",
        json={"description": "short"}
    )

    assert response.status_code == 422


def test_ai_intake_uses_local_fallback(monkeypatch):
    monkeypatch.setattr(ai_intake, "get_api_key", lambda: None)

    response = client.post(
        "/ai/intake",
        json={
            "description": (
                "We use OpenAI GPT-4o for 200000 monthly API requests. "
                "Each request has 1500 input tokens and 600 output tokens."
            )
        }
    )

    assert response.status_code == 200
    result = response.json()

    assert result["success"] is True
    assert result["mode"] == "local_fallback"
    assert result["workload"]["monthly_requests"] == 200000
    assert result["workload"]["avg_input_tokens"] == 1500
    assert result["workload"]["avg_output_tokens"] == 600


def test_ai_intake_uses_gemini_result(monkeypatch):
    expected = {
        "monthly_requests": 200000,
        "avg_input_tokens": 1500,
        "avg_output_tokens": 600,
        "provider": "openai",
        "model": "gpt-4o",
        "quality": "balanced",
        "task_type": "coding",
        "repeated_input_share": 30,
        "batch_wait_hours": 2,
        "missing_fields": [],
    }

    monkeypatch.setattr(ai_intake, "get_api_key", lambda: "test-key")
    monkeypatch.setattr(
        ai_intake,
        "call_gemini",
        lambda description, api_key: expected,
    )

    response = client.post(
        "/ai/intake",
        json={"description": "We need a coding workload optimizer."}
    )

    assert response.status_code == 200
    assert response.json()["mode"] == "gemini"
    assert response.json()["workload"]["provider"] == "openai"


def test_ai_intake_falls_back_when_gemini_fails(monkeypatch):
    monkeypatch.setattr(ai_intake, "get_api_key", lambda: "test-key")

    def failing_gemini(description, api_key):
        raise ValueError("Invalid AI response")

    monkeypatch.setattr(ai_intake, "call_gemini", failing_gemini)

    response = client.post(
        "/ai/intake",
        json={
            "description": (
                "We use OpenAI GPT-4o for 200000 monthly API requests. "
                "Each request has 1500 input tokens and 600 output tokens."
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["mode"] == "local_fallback"


def test_ai_extraction_rejects_invalid_token_values():
    with pytest.raises(ValidationError):
        ai_intake.IntakeExtraction(
            monthly_requests=200000,
            avg_input_tokens=-100,
        )


def test_ai_extraction_rejects_invalid_repeated_input_share():
    with pytest.raises(ValidationError):
        ai_intake.IntakeExtraction(
            repeated_input_share=150,
        )


def test_ai_intake_falls_back_when_daily_budget_is_exhausted(monkeypatch):
    today = ai_intake.datetime.date.today().isoformat()
    monkeypatch.setattr(ai_intake, "get_api_key", lambda: "test-key")
    monkeypatch.setitem(ai_intake._ai_daily_usage, today, ai_intake.DAILY_AI_BUDGET_USD)
    monkeypatch.setattr(
        ai_intake,
        "call_gemini",
        lambda description, api_key: (_ for _ in ()).throw(AssertionError("Gemini must not be called")),
    )
    response = client.post("/ai/intake", json={
        "description": "We use OpenAI GPT-4o for 200000 monthly API requests. "
                       "Each request has 1500 input tokens and 600 output tokens."
    })
    assert response.status_code == 200
    assert response.json()["mode"] == "local_fallback"
    assert "daily AI budget" in response.json()["message"]
