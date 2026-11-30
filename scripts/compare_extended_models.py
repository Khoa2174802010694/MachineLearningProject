"""
Compare baseline and boosting classifiers using TRAIN-only cross-validation.

Run from the project root:
    python scripts/compare_extended_models.py

Protocol:
- Recreates the project's stratified 80/20 split (random_state=42).
- Compares the original five classifiers plus Gradient Boosting and XGBoost.
- Uses Stratified 5-fold CV on TRAIN for model selection.
- Selects the winner by mean CV F1 (tie-break: mean CV PR-AUC).
- Generates OOF probabilities for the selected model and chooses its F1 threshold.
- Evaluates only the selected winner on the held-out TEST partition.
- Does not overwrite existing models or results.

Note:
The historical TEST set has already been inspected in previous experiments.
Treat this run as an extension of the existing exploratory work, not as a
brand-new untouched external validation.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import (
    GradientBoostingClassifier,
    RandomForestClassifier,
)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import (
    StratifiedKFold,
    cross_val_predict,
    cross_validate,
    train_test_split,
)
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "ai4i2020.csv"
OUTPUT_DIR = BASE_DIR / "outputs"
MODEL_DIR = BASE_DIR / "models"

TARGET = "Machine failure"
RANDOM_STATE = 42
TEST_SIZE = 0.20
N_SPLITS = 5


def load_and_split():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)
    if TARGET not in df.columns:
        raise ValueError(f"Missing target column: {TARGET}")

    drop_columns = [
        "UDI", "Product ID", "TWF", "HDF", "PWF", "OSF", "RNF"
    ]
    X = df.drop(columns=drop_columns + [TARGET], errors="ignore")
    y = df[TARGET].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )
    return X_train, X_test, y_train, y_test


def build_preprocessor(X_train):
    categorical = X_train.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()
    numerical = X_train.select_dtypes(
        include=["number"]
    ).columns.tolist()

    numeric_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore")),
    ])
    return ColumnTransformer([
        ("num", numeric_pipeline, numerical),
        ("cat", categorical_pipeline, categorical),
    ])


def build_models():
    models = {
        "Logistic Regression": LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
            random_state=RANDOM_STATE,
        ),
        "KNN": KNeighborsClassifier(
            n_neighbors=5,
            weights="distance",
        ),
        "Decision Tree": DecisionTreeClassifier(
            max_depth=8,
            class_weight="balanced",
            random_state=RANDOM_STATE,
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=200,
            max_depth=12,
            class_weight="balanced",
            random_state=RANDOM_STATE,
            n_jobs=1,
        ),
        "SVM": SVC(
            kernel="rbf",
            C=1.0,
            probability=True,
            class_weight="balanced",
            random_state=RANDOM_STATE,
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=3,
            random_state=RANDOM_STATE,
        ),
    }

    try:
        from xgboost import XGBClassifier
    except ImportError as exc:
        raise ImportError(
            "XGBoost is not installed. Activate the project venv and run: "
            "python -m pip install xgboost"
        ) from exc

    models["XGBoost"] = XGBClassifier(
        n_estimators=200,
        max_depth=4,
        learning_rate=0.05,
        subsample=0.9,
        colsample_bytree=0.9,
        objective="binary:logistic",
        eval_metric="logloss",
        random_state=RANDOM_STATE,
        n_jobs=1,
        tree_method="hist",
    )
    return models


def select_threshold(y_true, probabilities):
    thresholds = np.round(np.arange(0.10, 0.901, 0.01), 2)
    rows = []
    for threshold in thresholds:
        predictions = (probabilities >= threshold).astype(int)
        rows.append({
            "threshold": float(threshold),
            "precision": precision_score(
                y_true, predictions, zero_division=0
            ),
            "recall": recall_score(
                y_true, predictions, zero_division=0
            ),
            "f1": f1_score(y_true, predictions, zero_division=0),
        })

    table = pd.DataFrame(rows)
    best_f1 = table["f1"].max()
    tied = table[table["f1"] == best_f1]
    # Prefer the higher threshold on an F1 tie to reduce false alarms.
    best = tied.sort_values("threshold", ascending=False).iloc[0]
    return float(best["threshold"]), table


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/6] Loading dataset and recreating stratified split...")
    X_train, X_test, y_train, y_test = load_and_split()
    print(
        f"Train: {len(X_train)} rows | Test: {len(X_test)} rows | "
        f"Train failure rate: {y_train.mean():.3%}"
    )

    preprocessor = build_preprocessor(X_train)
    models = build_models()
    cv = StratifiedKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_STATE,
    )

    scoring = {
        "f1": "f1",
        "precision": "precision",
        "recall": "recall",
        "pr_auc": "average_precision",
        "roc_auc": "roc_auc",
    }

    print("\n[2/6] Running TRAIN-only stratified cross-validation...")
    rows = []
    for name, classifier in models.items():
        print(f"  Evaluating {name}...")
        pipeline = Pipeline([
            ("preprocessor", build_preprocessor(X_train)),
            ("classifier", classifier),
        ])
        scores = cross_validate(
            pipeline,
            X_train,
            y_train,
            cv=cv,
            scoring=scoring,
            n_jobs=-1,
            return_train_score=False,
            error_score="raise",
        )
        row = {"Model": name}
        for metric in scoring:
            values = scores[f"test_{metric}"]
            row[f"CV {metric.upper()} mean"] = float(np.mean(values))
            row[f"CV {metric.upper()} std"] = float(np.std(values))
        rows.append(row)

    comparison = pd.DataFrame(rows).sort_values(
        by=["CV F1 mean", "CV PR_AUC mean"],
        ascending=False,
    ).reset_index(drop=True)

    winner_name = comparison.iloc[0]["Model"]
    print("\n[3/6] Selected model using TRAIN CV only:")
    print(comparison.to_string(index=False))
    print(f"\nWinner: {winner_name}")

    winner = Pipeline([
        ("preprocessor", build_preprocessor(X_train)),
        ("classifier", models[winner_name]),
    ])

    print("\n[4/6] Generating TRAIN OOF probabilities for threshold selection...")
    oof_probabilities = cross_val_predict(
        winner,
        X_train,
        y_train,
        cv=cv,
        method="predict_proba",
        n_jobs=-1,
    )[:, 1]
    threshold, threshold_table = select_threshold(
        y_train, oof_probabilities
    )
    print(f"Selected TRAIN OOF threshold: {threshold:.2f}")

    print("\n[5/6] Fitting winner on TRAIN and evaluating it on TEST once...")
    winner.fit(X_train, y_train)
    test_probabilities = winner.predict_proba(X_test)[:, 1]
    test_predictions = (test_probabilities >= threshold).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_test, test_predictions, labels=[0, 1]
    ).ravel()

    test_metrics = {
        "model": winner_name,
        "threshold": threshold,
        "accuracy": float(accuracy_score(y_test, test_predictions)),
        "precision": float(precision_score(
            y_test, test_predictions, zero_division=0
        )),
        "recall": float(recall_score(
            y_test, test_predictions, zero_division=0
        )),
        "f1": float(f1_score(
            y_test, test_predictions, zero_division=0
        )),
        "roc_auc": float(roc_auc_score(y_test, test_probabilities)),
        "pr_auc": float(average_precision_score(
            y_test, test_probabilities
        )),
        "true_negative": int(tn),
        "false_positive": int(fp),
        "false_negative": int(fn),
        "true_positive": int(tp),
    }

    print("\nSelected model TEST metrics:")
    for key, value in test_metrics.items():
        print(f"  {key}: {value}")

    print("\n[6/6] Saving timestamped artifacts without overwriting...")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_path = OUTPUT_DIR / f"extended_model_cv_{timestamp}.csv"
    threshold_path = OUTPUT_DIR / f"extended_model_threshold_oof_{timestamp}.csv"
    summary_path = OUTPUT_DIR / f"extended_model_summary_{timestamp}.json"
    model_path = MODEL_DIR / f"extended_winner_{timestamp}.pkl"

    comparison.to_csv(results_path, index=False, encoding="utf-8-sig")
    threshold_table.to_csv(
        threshold_path, index=False, encoding="utf-8-sig"
    )
    joblib.dump(winner, model_path)

    summary = {
        "experiment": "Extended model comparison",
        "dataset": "data/ai4i2020.csv",
        "target": TARGET,
        "random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "cv": f"StratifiedKFold(n_splits={N_SPLITS}, shuffle=True)",
        "selection_rule": "Highest mean TRAIN CV F1; tie-break by mean CV PR-AUC",
        "selected_model": winner_name,
        "selected_threshold": threshold,
        "test_evaluated_only_for_selected_model": True,
        "test_metrics": test_metrics,
        "artifacts": {
            "cv_comparison": str(results_path.relative_to(BASE_DIR)),
            "threshold_oof": str(threshold_path.relative_to(BASE_DIR)),
            "summary": str(summary_path.relative_to(BASE_DIR)),
            "model": str(model_path.relative_to(BASE_DIR)),
        },
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "caveat": (
            "The historical held-out test partition has been inspected in "
            "earlier experiments; this is not a fresh external validation."
        ),
    }
    summary_path.write_text(
        json.dumps(summary, ensure_ascii=False, indent=4),
        encoding="utf-8",
    )

    print("\nSaved:")
    print(f"  {results_path}")
    print(f"  {threshold_path}")
    print(f"  {summary_path}")
    print(f"  {model_path}")
    print("\nExisting best_model.pkl and random_forest_tuned.pkl were not changed.")


if __name__ == "__main__":
    main()
