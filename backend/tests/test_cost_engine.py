
import pytest
from fastapi import HTTPException

from main import (
    Workload,
    MODEL_CATALOG,
    calculate_monthly_cost,
)


def create_workload(**overrides):
    model_id, pricing = next(iter(MODEL_CATALOG.items()))

    data = {
        "provider": pricing["provider"],
        "model": model_id,
        "requests": 100000,
        "inputTokens": 1000,
        "outputTokens": 500,
        "taskType": "chat",
        "quality": "balanced",
        "repeatedInput": 0,
        "batchProcessing": "none",
    }

    data.update(overrides)
    return Workload(**data)


def test_monthly_cost_calculation():
    workload = create_workload()
    result = calculate_monthly_cost(workload)

    expected_input = (
        workload.requests
        * workload.inputTokens
        * result["input_price_per_million"]
        / 1_000_000
    )

    expected_output = (
        workload.requests
        * workload.outputTokens
        * result["output_price_per_million"]
        / 1_000_000
    )

    assert result["input_cost"] == round(expected_input, 4)
    assert result["output_cost"] == round(expected_output, 4)
    assert result["monthly_cost"] == round(
        expected_input + expected_output, 4
    )


def test_zero_input_tokens():
    workload = create_workload(inputTokens=0)
    result = calculate_monthly_cost(workload)

    assert result["input_cost"] == 0


def test_zero_output_tokens():
    workload = create_workload(outputTokens=0)
    result = calculate_monthly_cost(workload)

    assert result["output_cost"] == 0


def test_unknown_model_is_rejected():
    workload = create_workload(model="unknown-model")

    with pytest.raises(HTTPException) as error:
        calculate_monthly_cost(workload)

    assert error.value.status_code == 400


def test_wrong_provider_is_rejected():
    workload = create_workload(provider="wrong-provider")

    with pytest.raises(HTTPException) as error:
        calculate_monthly_cost(workload)

    assert error.value.status_code == 400
