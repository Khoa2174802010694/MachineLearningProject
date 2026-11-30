"""
Connect the tuned ML model, SHAP explanations, and Expected Loss.

The same saved model is used for probability calculation and SHAP explanation,
so the UI can avoid mixing historical probabilities from older model versions
with explanations from the tuned model.

Expected Loss = failure_probability * user_configured_failure_impact.

Failure impact is an operational scenario assumption, not a value learned
from the AI4I dataset. This module does not write to SQLite.
"""

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from src.shap_explainer import RandomForestShapExplainer, load_shap_explainer


DEFAULT_MODEL_PATH = (
    Path(__file__).resolve().parent.parent
    / "models"
    / "extended_winner_20261128_162850.pkl"
)


def _to_dataframe(machine_features: dict[str, Any] | pd.DataFrame) -> pd.DataFrame:
    if isinstance(machine_features, dict):
        X = pd.DataFrame([machine_features])
    elif isinstance(machine_features, pd.DataFrame):
        X = machine_features.copy()
    else:
        raise TypeError("machine_features must be a dict or pandas DataFrame.")

    if X.empty:
        raise ValueError("machine_features cannot be empty.")
    if not X.columns.is_unique:
        raise ValueError("machine_features contains duplicate columns.")
    return X


def predict_failure_probabilities(
    machine_features: pd.DataFrame,
    model_path: str | Path = DEFAULT_MODEL_PATH,
) -> np.ndarray:
    """
    Predict failure probabilities for one or more machines using the tuned
    pipeline. Returns probabilities for class Machine failure = 1.
    """
    X = _to_dataframe(machine_features)

    model_path = Path(model_path)
    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found: {model_path}")

    pipeline = joblib.load(model_path)
    if not hasattr(pipeline, "predict_proba"):
        raise TypeError("Saved model does not support predict_proba.")

    probabilities = pipeline.predict_proba(X)
    classes = list(pipeline.named_steps["classifier"].classes_)
    if 1 not in classes:
        raise ValueError("Model does not contain positive class label 1.")

    return np.asarray(probabilities[:, classes.index(1)], dtype=float)


def explain_machine_risk(
    machine_features: dict[str, Any] | pd.DataFrame,
    failure_impact: float,
    model_path: str | Path = DEFAULT_MODEL_PATH,
    top_n: int = 5,
) -> dict[str, Any]:
    """Predict and explain exactly one machine, then calculate Expected Loss."""
    try:
        impact = float(failure_impact)
    except (TypeError, ValueError) as exc:
        raise ValueError("failure_impact must be a numeric value.") from exc

    if not np.isfinite(impact) or impact < 0:
        raise ValueError("failure_impact must be a finite non-negative value.")
    if not isinstance(top_n, int) or top_n < 1:
        raise ValueError("top_n must be a positive integer.")

    X_one_row = _to_dataframe(machine_features)
    if len(X_one_row) != 1:
        raise ValueError("Exactly one machine record must be provided.")

    explainer: RandomForestShapExplainer = load_shap_explainer(model_path)
    explanation = explainer.explain_instance(X_one_row)

    probability = explanation["probability"]
    expected_loss = probability * impact
    contributions = explanation["contributions"].head(top_n).copy()

    return {
        "failure_probability": probability,
        "predicted_failure": explanation["prediction"],
        "failure_impact": impact,
        "expected_loss": expected_loss,
        "base_value": explanation["base_value"],
        "top_contributions": contributions,
        "interpretation_note": (
            "XGBoost SHAP values explain the classifier raw margin (log-odds), "
            "not direct failure probabilities or physical causality. "
            "Failure impact is a user-configured assumption."
        ),
        "shap_output_scale": "raw_margin_log_odds",
    }
