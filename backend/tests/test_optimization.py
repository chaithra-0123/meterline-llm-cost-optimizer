
import main
import pytest


def test_savings_are_not_double_counted(monkeypatch):
    catalog = {
        "current-model": {
            "name": "Current Model",
            "provider": "openai",
            "tier": "flagship",
            "input": 10,
            "cached_input": 2,
            "output": 20,
        },
        "cheap-model": {
            "name": "Cheap Model",
            "provider": "openai",
            "tier": "small",
            "input": 5,
            "cached_input": 1,
            "output": 10,
        },
    }

    monkeypatch.setattr(main, "MODEL_CATALOG", catalog)

    def fake_calculate(workload):
        cost = (
            2000
            if workload.model == "current-model"
            else 1000
        )

        return {
            "monthly_cost": cost,
            "model_name": catalog[workload.model]["name"],
        }

    monkeypatch.setattr(
        main,
        "calculate_monthly_cost",
        fake_calculate,
    )

    workload = main.Workload(
        provider="openai",
        model="current-model",
        requests=1,
        inputTokens=2000,
        outputTokens=1000,
        taskType="chat",
        quality="economy",
        repeatedInput=100,
        batchProcessing="yes",
    )

    result = main.optimize_workload(workload)

    total_breakdown = round(
        result["model_savings"]
        + result["cache_savings"]
        + result["batch_savings"]
        + result["capacity_savings"],
        4,
    )

    assert result["monthly_savings"] == total_breakdown
    assert result["monthly_savings"] >= 0
    assert result["optimized_monthly_cost"] >= 0


@pytest.mark.parametrize(
    "percentage, expected_savings",
    [
        (0, 0),
        (40, 200),
        (100, 500),
    ],
)
def test_batch_savings_by_eligible_percentage(
    monkeypatch,
    percentage,
    expected_savings,
):
    catalog = {
        "current-model": {
            "name": "Current Model",
            "provider": "openai",
            "tier": "flagship",
            "input": 10,
            "output": 20,
        },
        "cheap-model": {
            "name": "Cheap Model",
            "provider": "openai",
            "tier": "small",
            "input": 5,
            "output": 10,
        },
    }

    monkeypatch.setattr(main, "MODEL_CATALOG", catalog)

    def fake_calculate(workload):
        cost = (
            2000
            if workload.model == "current-model"
            else 1000
        )

        return {
            "monthly_cost": cost,
            "model_name": catalog[workload.model]["name"],
        }

    monkeypatch.setattr(
        main,
        "calculate_monthly_cost",
        fake_calculate,
    )

    workload = main.Workload(
        provider="openai",
        model="current-model",
        requests=100,
        inputTokens=1000,
        outputTokens=500,
        taskType="chat",
        quality="economy",
        repeatedInput=0,
        batchProcessing="no",
        batchEligiblePercentage=percentage,
    )

    result = main.optimize_workload(workload)

    assert result["batch_savings"] == expected_savings

def test_routing_savings_for_easy_tasks(monkeypatch):
    catalog = {
        "flagship-model": {
            "name": "Flagship Model",
            "provider": "openai",
            "tier": "flagship",
            "input": 10,
            "output": 20,
        },
        "mid-model": {
            "name": "Mid Model",
            "provider": "openai",
            "tier": "mid",
            "input": 5,
            "output": 10,
        },
        "small-model": {
            "name": "Small Model",
            "provider": "openai",
            "tier": "small",
            "input": 1,
            "output": 2,
        },
    }

    monkeypatch.setattr(main, "MODEL_CATALOG", catalog)

    def fake_calculate(workload):
        costs = {
            "flagship-model": 3000,
            "mid-model": 2000,
            "small-model": 1000,
        }

        return {
            "monthly_cost": costs[workload.model],
            "model_name": catalog[workload.model]["name"],
        }

    monkeypatch.setattr(
        main,
        "calculate_monthly_cost",
        fake_calculate,
    )

    workload = main.Workload(
        provider="openai",
        model="flagship-model",
        requests=100,
        inputTokens=1000,
        outputTokens=500,
        taskType="chat",
        quality="balanced",
        repeatedInput=0,
        batchProcessing="no",
    )

    result = main.optimize_workload(workload   )
    
    assert result["model_savings"] == 1000
    assert result["routing_savings"] == 300
    assert result["capacity_savings"] == 340
    assert result["monthly_savings"] == 1640

    total_savings = (
     result["model_savings"]
    + result["routing_savings"]
    + result["cache_savings"]
    + result["batch_savings"]
    + result["capacity_savings"]
)

    assert round(total_savings, 2) == round(result["monthly_savings"], 2)

def test_report_has_dynamic_social_preview_image(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DATABASE_PATH", tmp_path / "reports.db")
    main.initialize_database()
    created = main.create_report(main.ReportRequest(
        results={"current": 1200, "optimized": 400, "monthlySavings": 800, "annualSavings": 9600},
        workloads=[{"model": "gpt-5.4", "provider": "openai", "requests": 1000}],
    ))
    report_id = created["report_id"]
    image_response = main.get_report_og_image(report_id)
    assert image_response.media_type == "image/svg+xml"
    assert "$800" in image_response.body.decode()
