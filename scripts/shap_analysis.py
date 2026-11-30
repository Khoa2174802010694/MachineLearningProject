"""
SHAP Explainability Analysis for the tuned Random Forest model.

Model:
    models/random_forest_tuned.pkl

Dataset:
    data/ai4i2020.csv

Outputs:
    outputs/shap_global_feature_importance.csv
    outputs/shap_summary_values.csv
    figures/shap_summary_beeswarm.png
    figures/shap_summary_bar.png
    figures/shap_dependence_<feature>.png

Important:
- Uses the TRAIN partition only (same split as train.py).
- Does not retrain or modify the saved model.
- Does not use the held-out TEST partition.
- SHAP describes model behavior, not physical causality.
"""

from pathlib import Path
import warnings

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap

from sklearn.model_selection import train_test_split


# ============================================================
# 1. PATHS AND SETTINGS
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "ai4i2020.csv"
MODEL_PATH = BASE_DIR / "models" / "random_forest_tuned.pkl"

OUTPUT_DIR = BASE_DIR / "outputs"
FIGURE_DIR = BASE_DIR / "figures"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
FIGURE_DIR.mkdir(parents=True, exist_ok=True)

TARGET = "Machine failure"
RANDOM_STATE = 42
TEST_SIZE = 0.20

# Maximum number of training records to explain.
# Increase this if runtime and memory permit.
MAX_EXPLAIN_SAMPLES = 1000

# Number of top features for dependence plots.
TOP_DEPENDENCE_FEATURES = 3


# ============================================================
# 2. LOAD DATA AND RECREATE TRAIN PARTITION
# ============================================================

def load_training_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Tuned model not found: {MODEL_PATH}")

    df = pd.read_csv(DATA_PATH)

    if TARGET not in df.columns:
        raise ValueError(f"Target column '{TARGET}' is missing.")

    columns_to_drop = [
        "UDI",
        "Product ID",
        "TWF",
        "HDF",
        "PWF",
        "OSF",
        "RNF",
    ]

    X = df.drop(columns=columns_to_drop + [TARGET], errors="ignore")
    y = df[TARGET]

    X_train, _, y_train, _ = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    # Reproducible sample, selected from TRAIN only.
    sample_size = min(MAX_EXPLAIN_SAMPLES, len(X_train))
    X_explain = X_train.sample(
        n=sample_size,
        random_state=RANDOM_STATE,
    )

    y_explain = y_train.loc[X_explain.index]

    return X_explain, y_explain


# ============================================================
# 3. TRANSFORM FEATURES USING THE SAVED PIPELINE
# ============================================================

def transform_features(model, X):
    if not hasattr(model, "named_steps"):
        raise TypeError(
            "The saved model is not a sklearn Pipeline. "
            "Expected a pipeline with preprocessor and classifier steps."
        )

    if "preprocessor" not in model.named_steps:
        raise KeyError("Pipeline step 'preprocessor' was not found.")

    if "classifier" not in model.named_steps:
        raise KeyError("Pipeline step 'classifier' was not found.")

    preprocessor = model.named_steps["preprocessor"]
    classifier = model.named_steps["classifier"]

    transformed = preprocessor.transform(X)

    # SHAP TreeExplainer expects a dense matrix for this workflow.
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()

    transformed = np.asarray(transformed)

    try:
        feature_names = preprocessor.get_feature_names_out()
    except Exception:
        feature_names = [
            f"feature_{index}" for index in range(transformed.shape[1])
        ]

    feature_names = [str(name) for name in feature_names]

    if transformed.shape[1] != len(feature_names):
        raise ValueError(
            "Feature-name count does not match transformed feature count."
        )

    X_transformed = pd.DataFrame(
        transformed,
        columns=feature_names,
        index=X.index,
    )

    return classifier, X_transformed


# ============================================================
# 4. COMPUTE SHAP VALUES
# ============================================================

def extract_positive_class_shap_values(raw_shap_values, n_features):
    """
    Normalize SHAP output across SHAP versions.

    For binary classification, the positive class is Machine failure = 1.
    """
    if isinstance(raw_shap_values, list):
        if len(raw_shap_values) == 2:
            values = np.asarray(raw_shap_values[1])
        elif len(raw_shap_values) == 1:
            values = np.asarray(raw_shap_values[0])
        else:
            raise ValueError(
                f"Unexpected list output with {len(raw_shap_values)} classes."
            )
    else:
        values = np.asarray(raw_shap_values)

        # Newer SHAP versions may return:
        # (samples, features, classes)
        if values.ndim == 3:
            if values.shape[-1] == 2:
                values = values[:, :, 1]
            elif values.shape[1] == 2:
                values = values[:, 1, :]
            else:
                raise ValueError(
                    f"Cannot identify positive class in SHAP shape {values.shape}."
                )

    if values.ndim != 2:
        raise ValueError(
            f"Expected 2D SHAP values, received shape {values.shape}."
        )

    if values.shape[1] != n_features:
        raise ValueError(
            "SHAP feature dimension does not match transformed data: "
            f"{values.shape[1]} vs {n_features}."
        )

    return values


def calculate_shap_values(classifier, X_transformed):
    print(
        f"Computing SHAP values for {len(X_transformed)} training samples "
        f"and {X_transformed.shape[1]} transformed features..."
    )

    explainer = shap.TreeExplainer(classifier)

    # Avoid SHAP's additivity check rejecting tiny floating-point differences.
    raw_values = explainer.shap_values(
        X_transformed,
        check_additivity=False,
    )

    shap_values = extract_positive_class_shap_values(
        raw_values,
        n_features=X_transformed.shape[1],
    )

    return explainer, shap_values


# ============================================================
# 5. SAVE GLOBAL FEATURE IMPORTANCE AND SHAP VALUES
# ============================================================

def save_tables(X_transformed, shap_values):
    mean_abs = np.abs(shap_values).mean(axis=0)

    importance = pd.DataFrame({
        "feature": X_transformed.columns,
        "mean_absolute_shap": mean_abs,
    }).sort_values(
        "mean_absolute_shap",
        ascending=False,
    )

    importance.insert(
        0,
        "rank",
        range(1, len(importance) + 1),
    )

    importance_path = OUTPUT_DIR / "shap_global_feature_importance.csv"
    importance.to_csv(
        importance_path,
        index=False,
        encoding="utf-8-sig",
    )

    shap_values_df = pd.DataFrame(
        shap_values,
        columns=X_transformed.columns,
        index=X_transformed.index,
    )
    shap_values_df.index.name = "source_row_index"

    shap_values_path = OUTPUT_DIR / "shap_summary_values.csv"
    shap_values_df.to_csv(
        shap_values_path,
        encoding="utf-8-sig",
    )

    return importance, importance_path, shap_values_path


# ============================================================
# 6. SAVE VISUALIZATIONS
# ============================================================

def save_plots(X_transformed, shap_values, importance):
    plt.close("all")

    # Beeswarm summary: direction and magnitude of feature effects.
    plt.figure()
    shap.summary_plot(
        shap_values,
        X_transformed,
        show=False,
        max_display=15,
    )
    plt.title("SHAP Summary - Random Forest")
    plt.tight_layout()
    beeswarm_path = FIGURE_DIR / "shap_summary_beeswarm.png"
    plt.savefig(beeswarm_path, dpi=220, bbox_inches="tight")
    plt.close()

    # Global feature importance: mean absolute SHAP.
    plt.figure()
    shap.summary_plot(
        shap_values,
        X_transformed,
        plot_type="bar",
        show=False,
        max_display=15,
    )
    plt.title("Mean Absolute SHAP Feature Importance")
    plt.tight_layout()
    bar_path = FIGURE_DIR / "shap_summary_bar.png"
    plt.savefig(bar_path, dpi=220, bbox_inches="tight")
    plt.close()

    # Dependence plots for the three most influential features.
    dependence_paths = []

    top_features = importance["feature"].head(
        TOP_DEPENDENCE_FEATURES
    ).tolist()

    for feature in top_features:
        plt.figure()
        shap.dependence_plot(
            feature,
            shap_values,
            X_transformed,
            interaction_index="auto",
            show=False,
        )
        plt.title(f"SHAP Dependence - {feature}")
        plt.tight_layout()

        safe_name = (
            feature.replace("/", "_")
            .replace("\\", "_")
            .replace(" ", "_")
            .replace("[", "")
            .replace("]", "")
        )
        plot_path = FIGURE_DIR / f"shap_dependence_{safe_name}.png"
        plt.savefig(plot_path, dpi=220, bbox_inches="tight")
        plt.close()
        dependence_paths.append(plot_path)

    return beeswarm_path, bar_path, dependence_paths


# ============================================================
# 7. MAIN
# ============================================================

def main():
    warnings.filterwarnings(
        "ignore",
        message=".*feature names.*",
    )

    print("[1/5] Loading tuned model and TRAIN data...")
    model = joblib.load(MODEL_PATH)
    X_explain, y_explain = load_training_data()

    print(f"Explained training samples: {len(X_explain)}")
    print(f"Failure samples in explanation subset: {int(y_explain.sum())}")

    print("\n[2/5] Applying saved preprocessing pipeline...")
    classifier, X_transformed = transform_features(
        model,
        X_explain,
    )

    print(f"Transformed feature count: {X_transformed.shape[1]}")

    print("\n[3/5] Computing SHAP values...")
    _, shap_values = calculate_shap_values(
        classifier,
        X_transformed,
    )

    print("\n[4/5] Saving tables...")
    importance, importance_path, shap_values_path = save_tables(
        X_transformed,
        shap_values,
    )

    print("\n[5/5] Saving plots...")
    beeswarm_path, bar_path, dependence_paths = save_plots(
        X_transformed,
        shap_values,
        importance,
    )

    print("\nTOP 15 FEATURES BY MEAN ABSOLUTE SHAP")
    print(importance.head(15).to_string(index=False))

    print("\nSaved files:")
    print(f"  {importance_path}")
    print(f"  {shap_values_path}")
    print(f"  {beeswarm_path}")
    print(f"  {bar_path}")

    for path in dependence_paths:
        print(f"  {path}")

    print("\nAnalysis completed.")
    print("Only the TRAIN partition was used.")
    print("The saved model and held-out TEST set were not modified.")


if __name__ == "__main__":
    main()
