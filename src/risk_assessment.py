"""Risk assessment utilities for Smart Maintenance Planning.

This module converts model-predicted failure probabilities and user-supplied
failure-impact estimates into transparent expected-loss indicators.

Important:
- failure_probability must be a probability in [0, 1], not a percentage.
- failure_impact is an estimated monetary impact in a consistent currency unit.
- expected_loss is an estimate, not observed financial loss or causal proof.
"""

from __future__ import annotations

from typing import Iterable, Mapping, Any

import pandas as pd


REQUIRED_COLUMNS = {
    "machine_code",
    "failure_probability",
    "failure_impact",
}


class RiskAssessmentError(ValueError):
    """Raised when risk-assessment input is invalid."""


def calculate_expected_loss(
    failure_probability: float,
    failure_impact: float,
) -> float:
    """Calculate expected loss = failure probability × estimated impact."""
    try:
        probability = float(failure_probability)
        impact = float(failure_impact)
    except (TypeError, ValueError) as exc:
        raise RiskAssessmentError(
            "Failure probability and failure impact must be numeric."
        ) from exc

    if not 0.0 <= probability <= 1.0:
        raise RiskAssessmentError(
            "failure_probability must be between 0 and 1."
        )

    if impact < 0.0:
        raise RiskAssessmentError("failure_impact cannot be negative.")

    return probability * impact


def assess_machine_risk(
    machines: pd.DataFrame | Iterable[Mapping[str, Any]],
) -> pd.DataFrame:
    """Validate machine inputs and rank machines by estimated expected loss.

    Required input columns:
        machine_code: unique equipment identifier
        failure_probability: model output in [0, 1]
        failure_impact: user-configured estimated impact, in one currency unit

    Optional columns are preserved in the returned DataFrame.
    """
    if isinstance(machines, pd.DataFrame):
        data = machines.copy()
    else:
        data = pd.DataFrame(list(machines))

    missing = REQUIRED_COLUMNS.difference(data.columns)
    if missing:
        raise RiskAssessmentError(
            "Missing required columns: " + ", ".join(sorted(missing))
        )

    if data.empty:
        data["expected_loss"] = pd.Series(dtype="float64")
        data["risk_rank"] = pd.Series(dtype="int64")
        return data

    if data["machine_code"].isna().any():
        raise RiskAssessmentError("machine_code cannot contain empty values.")

    data["machine_code"] = data["machine_code"].astype(str).str.strip()
    if (data["machine_code"] == "").any():
        raise RiskAssessmentError("machine_code cannot be blank.")

    if data["machine_code"].duplicated().any():
        duplicates = data.loc[
            data["machine_code"].duplicated(keep=False), "machine_code"
        ].tolist()
        raise RiskAssessmentError(
            f"Duplicate machine_code values: {duplicates}"
        )

    for column in ("failure_probability", "failure_impact"):
        data[column] = pd.to_numeric(data[column], errors="coerce")
        if data[column].isna().any():
            raise RiskAssessmentError(f"{column} must contain numeric values.")

    invalid_probability = ~data["failure_probability"].between(0.0, 1.0)
    if invalid_probability.any():
        raise RiskAssessmentError(
            "All failure_probability values must be between 0 and 1."
        )

    if (data["failure_impact"] < 0.0).any():
        raise RiskAssessmentError("failure_impact cannot be negative.")

    data["expected_loss"] = (
        data["failure_probability"] * data["failure_impact"]
    )

    # Stable sorting makes equal-risk rows deterministic.
    data = data.sort_values(
        by=["expected_loss", "machine_code"],
        ascending=[False, True],
        kind="mergesort",
    ).reset_index(drop=True)

    data["risk_rank"] = range(1, len(data) + 1)
    return data
