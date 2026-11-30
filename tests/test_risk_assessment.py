import pandas as pd
import pytest

from src.risk_assessment import (
    RiskAssessmentError,
    assess_machine_risk,
    calculate_expected_loss,
)


def test_expected_loss_calculation():
    assert calculate_expected_loss(0.60, 200_000_000) == 120_000_000


def test_probability_must_be_between_zero_and_one():
    with pytest.raises(RiskAssessmentError):
        calculate_expected_loss(60, 200_000_000)


def test_impact_cannot_be_negative():
    with pytest.raises(RiskAssessmentError):
        calculate_expected_loss(0.5, -100)


def test_risk_ranking_uses_expected_loss_not_probability_alone():
    machines = pd.DataFrame([
        {"machine_code": "CNC-001", "failure_probability": 0.80,
         "failure_impact": 100_000_000},
        {"machine_code": "CNC-002", "failure_probability": 0.60,
         "failure_impact": 200_000_000},
        {"machine_code": "CNC-003", "failure_probability": 0.90,
         "failure_impact": 20_000_000},
    ])

    result = assess_machine_risk(machines)

    assert result["machine_code"].tolist() == [
        "CNC-002", "CNC-001", "CNC-003"
    ]
    assert result["expected_loss"].tolist() == [
        120_000_000, 80_000_000, 18_000_000
    ]
    assert result["risk_rank"].tolist() == [1, 2, 3]


def test_duplicate_machine_codes_are_rejected():
    machines = [
        {"machine_code": "CNC-001", "failure_probability": 0.2,
         "failure_impact": 100},
        {"machine_code": "CNC-001", "failure_probability": 0.3,
         "failure_impact": 200},
    ]

    with pytest.raises(RiskAssessmentError):
        assess_machine_risk(machines)


def test_empty_input_returns_empty_result():
    result = assess_machine_risk(
        pd.DataFrame(columns=[
            "machine_code", "failure_probability", "failure_impact"
        ])
    )
    assert result.empty
    assert "expected_loss" in result.columns
    assert "risk_rank" in result.columns
