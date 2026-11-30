import pandas as pd
import pytest

from src.optimization import optimize_maintenance_plan


def sample_tasks():
    return pd.DataFrame([
        {
            "machine_id": 1, "machine_code": "M-001",
            "failure_probability": 0.8, "failure_impact": 1000,
            "maintenance_cost": 400, "labor_hours": 4,
            "effectiveness": 0.9,
        },
        {
            "machine_id": 2, "machine_code": "M-002",
            "failure_probability": 0.6, "failure_impact": 900,
            "maintenance_cost": 300, "labor_hours": 3,
            "effectiveness": 0.8,
        },
        {
            "machine_id": 3, "machine_code": "M-003",
            "failure_probability": 0.4, "failure_impact": 800,
            "maintenance_cost": 200, "labor_hours": 2,
            "effectiveness": 0.7,
        },
    ])


def test_optimizer_respects_budget_and_labor_constraints():
    result = optimize_maintenance_plan(
        sample_tasks(), budget=500, available_labor_hours=5
    )
    optimal = result["optimal"]
    assert optimal["budget_feasible"]
    assert optimal["labor_feasible"]
    assert optimal["total_cost"] <= 500
    assert optimal["total_labor_hours"] <= 5


def test_optimizer_is_at_least_as_good_as_baselines():
    result = optimize_maintenance_plan(
        sample_tasks(), budget=500, available_labor_hours=5
    )
    optimal_benefit = result["optimal"]["total_estimated_benefit"]
    assert optimal_benefit >= result["highest_expected_loss"][
        "total_estimated_benefit"
    ] - 1e-8
    assert optimal_benefit >= result["benefit_per_cost"][
        "total_estimated_benefit"
    ] - 1e-8


def test_invalid_effectiveness_is_rejected():
    tasks = sample_tasks()
    tasks.loc[0, "effectiveness"] = 1.2
    with pytest.raises(ValueError, match="effectiveness"):
        optimize_maintenance_plan(tasks, 500, 5)


def test_negative_budget_is_rejected():
    with pytest.raises(ValueError, match="budget"):
        optimize_maintenance_plan(sample_tasks(), -1, 5)


def test_duplicate_machine_ids_are_rejected():
    tasks = sample_tasks()
    tasks.loc[1, "machine_id"] = 1
    with pytest.raises(ValueError, match="unique"):
        optimize_maintenance_plan(tasks, 500, 5)


def test_zero_resources_selects_no_tasks():
    result = optimize_maintenance_plan(
        sample_tasks(), budget=0, available_labor_hours=0
    )
    assert result["optimal"]["selected_count"] == 0
    assert result["optimal"]["total_estimated_benefit"] == 0
