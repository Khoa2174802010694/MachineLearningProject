"""
SHAP analysis for the saved XGBoost pipeline.

Run from the project root:
    python scripts/shap_analysis_xgboost.py

Outputs:
    figures/xgboost_shap_summary_<timestamp>.png
    figures/xgboost_shap_bar_<timestamp>.png
    figures/xgboost_shap_dependence_<feature>_<timestamp>.png
    outputs/xgboost_shap_global_importance_<timestamp>.csv
    outputs/xgboost_shap_values_<timestamp>.csv
    outputs/xgboost_shap_summary_<timestamp>.json

The analysis uses the TRAIN partition only. SHAP values explain the XGBoost
model output (raw margin/log-odds), not calibrated failure probabilities.
Positive SHAP values push the prediction toward the failure class.
"""

from __future__ import annotations

import json
import re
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
DROP_COLUMNS = [
    "UDI",
    "Product ID",
    "TWF",
    "HDF",
    "PWF",
    "OSF",
    "RNF",
]
RANDOM_STATE = 42
SHAP_SAMPLE_SIZE = 1000
DEPENDENCE_TOP_N = 3


def make_timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def safe_filename(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9_-]+", "_", value)
    return value.strip("_").lower()


def load_training_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Saved model not found: {MODEL_PATH}")

    df = pd.read_csv(DATA_PATH)
    if TARGET not in df.columns:
        raise ValueError(f"Target column '{TARGET}' is missing from the dataset.")

    X = df.drop(columns=[TARGET] + DROP_COLUMNS, errors="ignore")
    y = df[TARGET].astype(int)

    X_train, _, y_train, _ = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=y,
    )
    return X_train, y_train


def normalize_shap_values(values):
    """Return the positive-class SHAP matrix for binary classification."""
    if isinstance(values, list):
        if len(values) == 2:
            values = values[1]
        else:
            values = values[-1]

    values = np.asarray(values)

    # Some SHAP/model combinations return (samples, features, classes).
    if values.ndim == 3:
        values = values[:, :, 1] if values.shape[2] > 1 else values[:, :, 0]

    if values.ndim != 2:
        raise ValueError(
            f"Unexpected SHAP output shape: {values.shape}. "
            "Expected a 2D matrix (samples, features)."
        )
    return values


def main():
    timestamp = make_timestamp()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/6] Loading saved XGBoost pipeline and recreating TRAIN split...")
    model = joblib.load(MODEL_PATH)

    if not hasattr(model, "named_steps"):
        raise TypeError("The saved model is not a scikit-learn Pipeline.")

    if "preprocessor" not in model.named_steps or "classifier" not in model.named_steps:
        raise KeyError(
            "Expected Pipeline steps named 'preprocessor' and 'classifier'. "
            f"Found: {list(model.named_steps)}"
        )

    X_train, y_train = load_training_data()
    print(
        f"TRAIN rows: {len(X_train)} | "
        f"failure rows: {int(y_train.sum())} | "
        f"failure rate: {y_train.mean():.3%}"
    )

    print("[2/6] Selecting a stratified TRAIN sample...")
    sample_size = min(SHAP_SAMPLE_SIZE, len(X_train))
    X_sample, _, y_sample, _ = train_test_split(
        X_train,
        y_train,
        train_size=sample_size,
        random_state=RANDOM_STATE,
        stratify=y_train,
    )

    print("[3/6] Applying the fitted preprocessing pipeline...")
    preprocessor = model.named_steps["preprocessor"]
    classifier = model.named_steps["classifier"]

    X_transformed = preprocessor.transform(X_sample)
    if hasattr(X_transformed, "toarray"):
        X_transformed = X_transformed.toarray()
    X_transformed = np.asarray(X_transformed)

    feature_names = preprocessor.get_feature_names_out()
    feature_names = [str(name) for name in feature_names]

    if X_transformed.shape[1] != len(feature_names):
        raise ValueError(
            "Transformed feature count does not match feature names: "
            f"{X_transformed.shape[1]} vs {len(feature_names)}"
        )

    X_shap = pd.DataFrame(X_transformed, columns=feature_names, index=X_sample.index)

    print("[4/6] Calculating SHAP values with TreeExplainer...")
    explainer = shap.TreeExplainer(classifier)

    # Pass a NumPy array to XGBoost's SHAP interface. The transformed feature
    # names contain characters such as [ and ], which XGBoost rejects when
    # constructing a DMatrix from a named DataFrame. Keep X_shap as a
    # DataFrame for readable feature labels in the plots and CSV files.
    raw_shap_values = explainer.shap_values(X_transformed)
    shap_values = normalize_shap_values(raw_shap_values)

    if shap_values.shape != X_shap.shape:
        raise ValueError(
            f"SHAP matrix shape {shap_values.shape} does not match "
            f"transformed data shape {X_shap.shape}."
        )

    print("[5/6] Saving global importance, SHAP values, and figures...")
    importance = np.abs(shap_values).mean(axis=0)
    importance_df = pd.DataFrame(
        {
            "feature": feature_names,
            "mean_abs_shap": importance,
        }
    ).sort_values("mean_abs_shap", ascending=False)

    importance_path = OUTPUT_DIR / f"xgboost_shap_global_importance_{timestamp}.csv"
    values_path = OUTPUT_DIR / f"xgboost_shap_values_{timestamp}.csv"
    summary_path = OUTPUT_DIR / f"xgboost_shap_summary_{timestamp}.json"

    importance_df.to_csv(importance_path, index=False, encoding="utf-8-sig")

    shap_values_df = pd.DataFrame(shap_values, columns=feature_names, index=X_sample.index)
    shap_values_df.insert(0, "actual_failure", y_sample.astype(int).values)
    shap_values_df.insert(0, "source_row_index", X_sample.index)
    shap_values_df.to_csv(values_path, index=False, encoding="utf-8-sig")

    summary = {
        "model_path": str(MODEL_PATH.relative_to(ROOT)),
        "dataset_path": str(DATA_PATH.relative_to(ROOT)),
        "analysis_partition": "TRAIN only",
        "train_rows": int(len(X_train)),
        "sample_rows": int(len(X_sample)),
        "sample_failures": int(y_sample.sum()),
        "sample_failure_rate": float(y_sample.mean()),
        "transformed_feature_count": int(len(feature_names)),
        "explainer": "shap.TreeExplainer",
        "output_space": "raw margin / log-odds",
        "interpretation": (
            "Positive SHAP values push the model output toward the failure class; "
            "negative values push it away from the failure class."
        ),
        "top_features": importance_df.head(10).to_dict(orient="records"),
        "files": {
            "global_importance_csv": str(importance_path.relative_to(ROOT)),
            "shap_values_csv": str(values_path.relative_to(ROOT)),
        },
    }

    # Global beeswarm summary plot.
    plt.figure()
    shap.summary_plot(
        shap_values,
        X_shap,
        feature_names=feature_names,
        show=False,
        max_display=min(15, len(feature_names)),
    )
    plt.title("XGBoost SHAP Summary (TRAIN sample)")
    plt.tight_layout()
    summary_figure = FIGURE_DIR / f"xgboost_shap_summary_{timestamp}.png"
    plt.savefig(summary_figure, dpi=220, bbox_inches="tight")
    plt.close()

    # Global mean absolute SHAP bar plot.
    plt.figure()
    shap.summary_plot(
        shap_values,
        X_shap,
        feature_names=feature_names,
        plot_type="bar",
        show=False,
        max_display=min(15, len(feature_names)),
    )
    plt.title("XGBoost Mean Absolute SHAP Importance")
    plt.tight_layout()
    bar_figure = FIGURE_DIR / f"xgboost_shap_bar_{timestamp}.png"
    plt.savefig(bar_figure, dpi=220, bbox_inches="tight")
    plt.close()

    # Dependence plots for the three most influential transformed features.
    dependence_files = []
    for feature in importance_df["feature"].head(DEPENDENCE_TOP_N):
        plt.figure()
        shap.dependence_plot(
            feature,
            shap_values,
            X_shap,
            feature_names=feature_names,
            interaction_index="auto",
            show=False,
        )
        plt.title(f"XGBoost SHAP Dependence: {feature}")
        plt.tight_layout()
        figure_path = FIGURE_DIR / (
            f"xgboost_shap_dependence_{safe_filename(feature)}_{timestamp}.png"
        )
        plt.savefig(figure_path, dpi=220, bbox_inches="tight")
        plt.close()
        dependence_files.append(str(figure_path.relative_to(ROOT)))

    summary["files"].update(
        {
            "summary_plot": str(summary_figure.relative_to(ROOT)),
            "bar_plot": str(bar_figure.relative_to(ROOT)),
            "dependence_plots": dependence_files,
        }
    )

    with summary_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, ensure_ascii=False, indent=2)

    print("\nTop features by mean absolute SHAP:")
    print(importance_df.head(10).to_string(index=False))

    print("\n[6/6] Completed. Saved files:")
    for path in [
        importance_path,
        values_path,
        summary_path,
        summary_figure,
        bar_figure,
        *[ROOT / item for item in dependence_files],
    ]:
        print(f"  {path}")

    print(
        "\nNOTE: SHAP values explain the XGBoost raw margin (log-odds), "
        "not direct failure probabilities."
    )


if __name__ == "__main__":
    main()
