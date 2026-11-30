"""
Transparent maintenance-plan optimization.

Decision model:
    maximize sum(benefit_i * x_i)
    subject to sum(cost_i * x_i) <= budget
               sum(hours_i * x_i) <= labor_hours
               x_i in {0, 1}

Benefit_i = failure_probability_i * failure_impact_i * effectiveness_i

This is an operations-research optimization layer, not an ML model.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp


REQUIRED_COLUMNS = {
    "machine_id",
    "machine_code",
    "failure_probability",
    "failure_impact",
    "maintenance_cost",
    "labor_hours",
    "effectiveness",
}


def _validate_inputs(
    tasks: pd.DataFrame | list[dict[str, Any]],
    budget: float,
    available_labor_hours: float,
) -> pd.DataFrame:
    if not np.isfinite(float(budget)) or float(budget) < 0:
        raise ValueError("budget must be a finite non-negative number.")
    if (
        not np.isfinite(float(available_labor_hours))
        or float(available_labor_hours) < 0
    ):
        raise ValueError(
            "available_labor_hours must be a finite non-negative number."
        )

    df = tasks.copy() if isinstance(tasks, pd.DataFrame) else pd.DataFrame(tasks)
    missing = REQUIRED_COLUMNS.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required task columns: {sorted(missing)}")
    if df.empty:
        raise ValueError("At least one maintenance task is required.")
    if df["machine_id"].isna().any() or df["machine_id"].duplicated().any():
        raise ValueError("Each task must have a unique, non-empty machine_id.")

    numeric_columns = [
        "failure_probability",
        "failure_impact",
        "maintenance_cost",
        "labor_hours",
        "effectiveness",
    ]
    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")
        if not np.isfinite(df[column].to_numpy(dtype=float)).all():
            raise ValueError(f"{column} must contain finite numeric values.")

    if not df["failure_probability"].between(0, 1).all():
        raise ValueError("failure_probability must be between 0 and 1.")
    if (df["failure_impact"] < 0).any():
        raise ValueError("failure_impact cannot be negative.")
    if (df["maintenance_cost"] < 0).any():
        raise ValueError("maintenance_cost cannot be negative.")
    if (df["labor_hours"] < 0).any():
        raise ValueError("labor_hours cannot be negative.")
    if not df["effectiveness"].between(0, 1).all():
        raise ValueError("effectiveness must be between 0 and 1.")

    df["estimated_benefit"] = (
        df["failure_probability"]
        * df["failure_impact"]
        * df["effectiveness"]
    )
    return df.reset_index(drop=True)


def _summarize(
    df: pd.DataFrame,
    selected: np.ndarray,
    strategy: str,
    budget: float,
    available_labor_hours: float,
) -> dict[str, Any]:
    result = df.copy()
    result["selected"] = selected.astype(bool)
    chosen = result[result["selected"]]

    total_cost = float(chosen["maintenance_cost"].sum())
    total_hours = float(chosen["labor_hours"].sum())
    total_benefit = float(chosen["estimated_benefit"].sum())

    return {
        "strategy": strategy,
        "tasks": result,
        "selected_machine_ids": chosen["machine_id"].tolist(),
        "selected_count": int(len(chosen)),
        "total_cost": total_cost,
        "total_labor_hours": total_hours,
        "total_estimated_benefit": total_benefit,
        "budget": float(budget),
        "available_labor_hours": float(available_labor_hours),
        "budget_feasible": total_cost <= float(budget) + 1e-8,
        "labor_feasible": (
            total_hours <= float(available_labor_hours) + 1e-8
        ),
    }


def _greedy_select(
    df: pd.DataFrame,
    budget: float,
    labor_hours: float,
    sort_key: str,
) -> np.ndarray:
    selected = np.zeros(len(df), dtype=bool)
    remaining_budget = float(budget)
    remaining_hours = float(labor_hours)

    ordered = df.sort_values(
        [sort_key, "estimated_benefit"],
        ascending=[False, False],
        kind="stable",
    )

    for index in ordered.index:
        row = df.loc[index]
        cost = float(row["maintenance_cost"])
        hours = float(row["labor_hours"])

        if (
            float(row["estimated_benefit"]) > 0
            and cost <= remaining_budget + 1e-8
            and hours <= remaining_hours + 1e-8
        ):
            selected[index] = True
            remaining_budget -= cost
            remaining_hours -= hours

    return selected


def optimize_maintenance_plan(
    tasks: pd.DataFrame | list[dict[str, Any]],
    budget: float,
    available_labor_hours: float,
) -> dict[str, Any]:
    """
    Return MILP optimum and two understandable feasible greedy baselines.

    Baselines:
    - highest_expected_loss: highest p_i * I_i first;
    - benefit_per_cost: highest estimated benefit / maintenance cost first.
      Zero-cost tasks with positive benefit receive an infinite ratio.
    """
    budget = float(budget)
    available_labor_hours = float(available_labor_hours)
    df = _validate_inputs(tasks, budget, available_labor_hours)

    n = len(df)
    benefits = df["estimated_benefit"].to_numpy(dtype=float)
    costs = df["maintenance_cost"].to_numpy(dtype=float)
    hours = df["labor_hours"].to_numpy(dtype=float)

    constraints = LinearConstraint(
        np.vstack([costs, hours]),
        lb=np.array([-np.inf, -np.inf]),
        ub=np.array([budget, available_labor_hours]),
    )

    solver_result = milp(
        c=-benefits,
        integrality=np.ones(n, dtype=int),
        bounds=Bounds(np.zeros(n), np.ones(n)),
        constraints=constraints,
        options={"disp": False},
    )

    if not solver_result.success or solver_result.x is None:
        raise RuntimeError(
            f"Maintenance optimization failed: {solver_result.message}"
        )

    milp_selected = solver_result.x >= 0.5

    df["expected_loss"] = (
        df["failure_probability"] * df["failure_impact"]
    )
    df["benefit_per_cost"] = np.where(
        df["maintenance_cost"].to_numpy(dtype=float) > 0,
        benefits / np.maximum(costs, 1e-12),
        np.where(benefits > 0, np.inf, 0.0),
    )

    high_risk_selected = _greedy_select(
        df, budget, available_labor_hours, "expected_loss"
    )
    ratio_selected = _greedy_select(
        df, budget, available_labor_hours, "benefit_per_cost"
    )

    return {
        "optimal": _summarize(
            df, milp_selected, "Constrained optimization", budget,
            available_labor_hours,
        ),
        "highest_expected_loss": _summarize(
            df, high_risk_selected, "Highest expected loss first", budget,
            available_labor_hours,
        ),
        "benefit_per_cost": _summarize(
            df, ratio_selected, "Benefit per cost greedy", budget,
            available_labor_hours,
        ),
        "solver_message": str(solver_result.message),
        "solver_objective": float(-solver_result.fun),
    }
