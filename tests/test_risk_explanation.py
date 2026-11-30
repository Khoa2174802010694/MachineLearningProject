"""Smoke tests for the SHAP-to-risk service.

Run from the project root:
    python -m pytest tests/test_risk_explanation.py -v
"""

import pandas as pd
import pytest

from src.risk_explanation import explain_machine_risk


SAMPLE_MACHINE = {
    "Type": "L",
    "Air temperature [K]": 300.0,
    "Process temperature [K]": 310.0,
    "Rotational speed [rpm]": 1500,
    "Torque [Nm]": 40.0,
    "Tool wear [min]": 100,
}


def test_explain_machine_risk_returns_expected_fields():
    result = explain_machine_risk(
        machine_features=SAMPLE_MACHINE,
        failure_impact=25_000_000,
    )

    assert 0.0 <= result["failure_probability"] <= 1.0
    assert result["predicted_failure"] in (0, 1)
    assert result["failure_impact"] == 25_000_000
    assert result["expected_loss"] == pytest.approx(
        result["failure_probability"] * 25_000_000
    )
    assert not result["top_contributions"].empty
    assert "shap_value" in result["top_contributions"].columns
    assert "feature_value" in result["top_contributions"].columns


def test_negative_failure_impact_is_rejected():
    with pytest.raises(ValueError):
        explain_machine_risk(
            machine_features=SAMPLE_MACHINE,
            failure_impact=-100,
        )


def test_multiple_machine_rows_are_rejected():
    # The service accepts a dict (one machine) or a DataFrame.
    # A DataFrame containing multiple machines must raise ValueError.
    multiple_machines = pd.DataFrame([
        SAMPLE_MACHINE,
        SAMPLE_MACHINE,
    ])

    with pytest.raises(ValueError, match="Exactly one machine"):
        explain_machine_risk(
            machine_features=multiple_machines,
            failure_impact=1000,
        )
