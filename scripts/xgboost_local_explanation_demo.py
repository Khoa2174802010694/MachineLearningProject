"""
Local SHAP explanation demo for one XGBoost machine-failure prediction.

Run from the project root:
    python scripts/xgboost_local_explanation_demo.py

The script:
- Loads the saved XGBoost preprocessing + classifier Pipeline.
- Recreates the original stratified 80/20 split (random_state=42).
- Selects the first TEST record predicted as failure at threshold 0.38.
- Explains that record with TreeExplainer.
- Saves a waterfall plot and a machine-level JSON report.

Important:
SHAP values explain the classifier's raw margin (log-odds), not probability
points. The predicted probability is reported separately.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from sklearn.model_selection import train_test_split


ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "ai4i2020.csv"
MODEL_PATH = ROOT / "models" / "extended_winner_20261128_162850.pkl"
OUTPUT_DIR = ROOT / "outputs"
FIGURE_DIR = ROOT / "figures"

TARGET = "Machine failure"
DROP_COLUMNS = ["UDI", "Product ID", "TWF", "HDF", "PWF", "OSF", "RNF"]
RANDOM_STATE = 42
THRESHOLD = 0.38


def main():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/6] Loading dataset and saved model...")
    df = pd.read_csv(DATA_PATH)
    model = joblib.load(MODEL_PATH)

    X = df.drop(columns=[TARGET] + DROP_COLUMNS, errors="ignore")
    y = df[TARGET].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=y,
    )
    print(f"Test records: {len(X_test)}")

    print("[2/6] Finding a TEST record predicted as failure...")
    probabilities = model.predict_proba(X_test)[:, 1]
    predicted = (probabilities >= THRESHOLD).astype(int)
    candidates = np.flatnonzero(predicted == 1)

    if len(candidates) == 0:
        raise RuntimeError(
            f"No TEST records were predicted as failure at threshold {THRESHOLD}. "
            "Check the saved model and threshold."
        )

    # Prefer a true positive for a clear demonstration, otherwise use the
    # first predicted-positive record and report its actual label.
    true_positive_candidates = [
        idx for idx in candidates if int(y_test.iloc[idx]) == 1
    ]
    selected_position = (
        true_positive_candidates[0]
        if true_positive_candidates
        else int(candidates[0])
    )

    sample = X_test.iloc[[selected_position]]
    actual_label = int(y_test.iloc[selected_position])
    probability = float(probabilities[selected_position])
    prediction = int(predicted[selected_position])

    print("[3/6] Transforming the selected record...")
    preprocessor = model.named_steps["preprocessor"]
    classifier = model.named_steps["classifier"]
    transformed = preprocessor.transform(sample)
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()
    transformed = np.asarray(transformed)

    feature_names = [str(x) for x in preprocessor.get_feature_names_out()]
    if transformed.shape[1] != len(feature_names):
        raise ValueError("Transformed feature count does not match feature names.")

    print("[4/6] Computing local SHAP values...")
    explainer = shap.TreeExplainer(classifier)
    raw_values = explainer.shap_values(transformed)

    if isinstance(raw_values, list):
        raw_values = raw_values[1] if len(raw_values) > 1 else raw_values[0]
    raw_values = np.asarray(raw_values)
    if raw_values.ndim == 3:
        raw_values = raw_values[:, :, 1] if raw_values.shape[2] > 1 else raw_values[:, :, 0]
    local_values = raw_values[0]

    expected = explainer.expected_value
    if isinstance(expected, (list, np.ndarray)):
        expected_array = np.asarray(expected).reshape(-1)
        base_value = float(expected_array[1] if len(expected_array) > 1 else expected_array[0])
    else:
        base_value = float(expected)

    # Build human-readable display values from the ORIGINAL input row.
    # SHAP values still correspond to the transformed model features; only
    # the labels and displayed feature values are converted back for humans.
    original_row = sample.iloc[0]
    display_names = []
    display_values = []
    display_records = []

    for transformed_name in feature_names:
        if transformed_name.startswith("num__"):
            original_name = transformed_name[len("num__"):]
            display_name = original_name
            display_value = float(original_row[original_name])
            if original_name == "Torque [Nm]":
                unit = "Nm"
            elif original_name == "Tool wear [min]":
                unit = "min"
            elif original_name == "Rotational speed [rpm]":
                unit = "rpm"
            elif original_name.endswith("[K]"):
                unit = "K"
            else:
                unit = ""
        elif transformed_name.startswith("cat__Type_"):
            category = transformed_name.rsplit("_", 1)[-1]
            display_name = f"Type = {category}"
            display_value = int(str(original_row["Type"]) == category)
            unit = "category indicator"
        else:
            display_name = transformed_name
            display_value = float(transformed[0][len(display_names)])
            unit = "transformed"

        display_names.append(display_name)
        display_values.append(display_value)
        display_records.append(
            {
                "feature": display_name,
                "display_value": display_value,
                "unit": unit,
                "shap_value": float(local_values[len(display_records)]),
                "direction": "toward_failure" if local_values[len(display_records)] > 0 else (
                    "away_from_failure" if local_values[len(display_records)] < 0 else "neutral"
                ),
            }
        )

    explanation = shap.Explanation(
        values=local_values,
        base_values=base_value,
        data=np.asarray(display_values, dtype=object),
        feature_names=display_names,
    )

    print("[5/6] Saving waterfall plot and local explanation...")
    plt.figure()
    shap.plots.waterfall(explanation, max_display=len(feature_names), show=False)
    plt.title("XGBoost Local SHAP Explanation")
    plt.tight_layout()
    plot_path = FIGURE_DIR / f"xgboost_local_waterfall_{timestamp}.png"
    plt.savefig(plot_path, dpi=220, bbox_inches="tight")
    plt.close()

    contributions = display_records
    contributions.sort(key=lambda item: abs(item["shap_value"]), reverse=True)

    original_inputs = {
        key: (value.item() if hasattr(value, "item") else value)
        for key, value in sample.iloc[0].to_dict().items()
    }

    report = {
        "model": "XGBoost",
        "model_path": str(MODEL_PATH.relative_to(ROOT)),
        "data_partition": "TEST demonstration record",
        "source_row_index": int(sample.index[0]),
        "actual_failure": actual_label,
        "predicted_failure": prediction,
        "threshold": THRESHOLD,
        "failure_probability": probability,
        "shap_output_space": "raw margin / log-odds",
        "base_value_raw_margin": base_value,
        "top_contributions": contributions,
        "original_input_features": original_inputs,
        "waterfall_plot": str(plot_path.relative_to(ROOT)),
        "interpretation_note": (
            "Positive SHAP values push the raw model output toward the failure "
            "class; negative values push it away. SHAP values are not probability "
            "percentage points."
        ),
    }

    report_path = OUTPUT_DIR / f"xgboost_local_explanation_{timestamp}.json"
    with report_path.open("w", encoding="utf-8") as file:
        json.dump(report, file, ensure_ascii=False, indent=2)

    contributions_df = pd.DataFrame(contributions)
    contributions_path = OUTPUT_DIR / f"xgboost_local_contributions_{timestamp}.csv"
    contributions_df.to_csv(contributions_path, index=False, encoding="utf-8-sig")

    print("\nSelected record:")
    print(f"  Source row index: {sample.index[0]}")
    print(f"  Actual failure: {actual_label}")
    print(f"  Predicted failure: {prediction}")
    print(f"  Failure probability: {probability:.4f}")
    print(f"  Threshold: {THRESHOLD:.2f}")
    print("\nTop SHAP contributions:")
    print(contributions_df.head(8).to_string(index=False))

    print("\n[6/6] Saved:")
    print(f"  {plot_path}")
    print(f"  {report_path}")
    print(f"  {contributions_path}")


if __name__ == "__main__":
    main()
