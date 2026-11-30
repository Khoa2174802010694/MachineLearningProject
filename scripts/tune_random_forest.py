"""
Hyperparameter tuning for Random Forest on the AI4I 2020 dataset.

Important:
- Uses the same 80/20 stratified split as train.py.
- Hyperparameters are selected using Stratified 5-Fold CV on TRAIN only.
- The test set is deliberately NOT evaluated in this script.
- Saves the tuned model and experiment outputs without overwriting existing files.
"""

import json
from pathlib import Path
from datetime import datetime

import joblib
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.model_selection import (
    GridSearchCV,
    StratifiedKFold,
    train_test_split,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


# ============================================================
# 1. PATHS AND CONFIGURATION
# ============================================================

# This file is intended to be saved as:
# <project_root>/scripts/tune_random_forest.py
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "ai4i2020.csv"
MODEL_DIR = BASE_DIR / "models"
OUTPUT_DIR = BASE_DIR / "outputs"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET = "Machine failure"
RANDOM_STATE = 42
TEST_SIZE = 0.20
N_SPLITS = 5
SCORING = "f1"


# ============================================================
# 2. LOAD AND PREPARE DATA
# ============================================================

def load_and_prepare_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}\n"
            "Make sure ai4i2020.csv is inside the project's data/ folder."
        )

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

    categorical_features = X.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    numerical_features = X.select_dtypes(
        include=["number"]
    ).columns.tolist()

    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])

    preprocessor = ColumnTransformer([
        ("num", numerical_pipeline, numerical_features),
        ("cat", categorical_pipeline, categorical_features),
    ])

    # Keep the same deterministic split as the existing training script.
    # X_test/y_test are intentionally not used for tuning or evaluation.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    print(f"Dataset rows: {len(df)}")
    print(f"Training rows: {len(X_train)}")
    print(f"Held-out test rows (not evaluated here): {len(X_test)}")
    print(f"Training failure rate: {y_train.mean():.4%}")

    return X_train, y_train, preprocessor


# ============================================================
# 3. DEFINE PIPELINE AND SEARCH SPACE
# ============================================================

def build_search(X_train, y_train, preprocessor):
    pipeline = Pipeline([
        ("preprocessor", preprocessor),
        (
            "classifier",
            RandomForestClassifier(
                class_weight="balanced",
                random_state=RANDOM_STATE,
                n_jobs=1,  # Avoid nested parallelism with GridSearchCV.
            ),
        ),
    ])

    # A deliberately moderate search space: 24 configurations,
    # each evaluated across 5 stratified folds (120 fits).
    param_grid = {
        "classifier__n_estimators": [200, 300],
        "classifier__max_depth": [8, 12, None],
        "classifier__min_samples_split": [2, 5],
        "classifier__min_samples_leaf": [1, 2],
        "classifier__max_features": ["sqrt"],
    }

    cv = StratifiedKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_STATE,
    )

    search = GridSearchCV(
        estimator=pipeline,
        param_grid=param_grid,
        scoring=SCORING,
        cv=cv,
        n_jobs=-1,
        refit=True,
        verbose=2,
        return_train_score=True,
        error_score="raise",
    )

    return search


# ============================================================
# 4. RUN TUNING AND SAVE ARTIFACTS
# ============================================================

def main():
    print("\n[1/4] Loading and preparing data...")
    X_train, y_train, preprocessor = load_and_prepare_data()

    print("\n[2/4] Configuring GridSearchCV...")
    search = build_search(X_train, y_train, preprocessor)

    print("\n[3/4] Running hyperparameter tuning on TRAIN only...")
    search.fit(X_train, y_train)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    # Save all CV configurations for later analysis/dashboard use.
    cv_results = pd.DataFrame(search.cv_results_)
    cv_results = cv_results.sort_values(
        by="rank_test_score",
        ascending=True,
    )

    csv_path = OUTPUT_DIR / f"random_forest_tuning_cv_{timestamp}.csv"
    cv_results.to_csv(csv_path, index=False, encoding="utf-8-sig")

    # Save the best fitted pipeline. This model has been refit on all
    # training rows by GridSearchCV. It has not been evaluated on Test.
    model_path = MODEL_DIR / "random_forest_tuned.pkl"
    joblib.dump(search.best_estimator_, model_path)

    summary = {
        "experiment": "Random Forest Hyperparameter Tuning",
        "dataset": str(DATA_PATH.relative_to(BASE_DIR)),
        "target": TARGET,
        "random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "cv": f"StratifiedKFold(n_splits={N_SPLITS}, shuffle=True)",
        "selection_metric": SCORING,
        "best_cv_f1_mean": float(search.best_score_),
        "best_params": search.best_params_,
        "number_of_candidates": int(len(cv_results)),
        "number_of_cv_fits": int(len(cv_results) * N_SPLITS),
        "test_set_evaluated": False,
        "model_path": str(model_path.relative_to(BASE_DIR)),
        "cv_results_path": str(csv_path.relative_to(BASE_DIR)),
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }

    summary_path = OUTPUT_DIR / f"random_forest_tuning_summary_{timestamp}.json"
    with summary_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, ensure_ascii=False, indent=4)

    print("\n[4/4] Tuning completed.")
    print("=" * 60)
    print(f"Best CV F1: {search.best_score_:.4f}")
    print("Best parameters:")
    for key, value in search.best_params_.items():
        print(f"  {key}: {value}")

    print("\nSaved files:")
    print(f"  Model:       {model_path}")
    print(f"  CV results:  {csv_path}")
    print(f"  Summary:     {summary_path}")

    print("\nNOTE: The held-out Test set was not evaluated.")
    print("Do not use Test results to choose another parameter configuration.")


if __name__ == "__main__":
    main()
