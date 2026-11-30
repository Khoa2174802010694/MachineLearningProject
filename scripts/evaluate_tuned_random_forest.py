"""
Final evaluation of the tuned Random Forest model.

Protocol:
1. Recreate the same stratified 80/20 split (random_state=42).
2. Generate out-of-fold probabilities on TRAIN only.
3. Select the F1-optimal threshold using TRAIN OOF probabilities.
4. Evaluate TEST exactly once at threshold 0.50 and the selected threshold.

The test set is not used for threshold selection.
"""

import json
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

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
    train_test_split,
)


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "ai4i2020.csv"
MODEL_PATH = BASE_DIR / "models" / "random_forest_tuned.pkl"
OUTPUT_DIR = BASE_DIR / "outputs"

TARGET = "Machine failure"
RANDOM_STATE = 42
TEST_SIZE = 0.20
N_SPLITS = 5


def load_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Tuned model not found: {MODEL_PATH}")

    df = pd.read_csv(DATA_PATH)

    drop_columns = [
        "UDI", "Product ID", "TWF", "HDF", "PWF", "OSF", "RNF"
    ]
    X = df.drop(columns=drop_columns + [TARGET], errors="ignore")
    y = df[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
        stratify=y,
    )

    return X_train, X_test, y_train, y_test


def choose_threshold(y_true, probabilities):
    thresholds = np.round(np.arange(0.10, 0.901, 0.05), 2)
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
            "f1": f1_score(
                y_true, predictions, zero_division=0
            ),
        })

    results = pd.DataFrame(rows)

    # If F1 ties, choose the higher threshold to reduce false alarms.
    best_f1 = results["f1"].max()
    best_rows = results[results["f1"] == best_f1]
    best_row = best_rows.sort_values(
        "threshold", ascending=False
    ).iloc[0]

    return float(best_row["threshold"]), results


def evaluate_at_threshold(y_true, probabilities, threshold):
    predictions = (probabilities >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(
        y_true, predictions, labels=[0, 1]
    ).ravel()

    return {
        "threshold": float(threshold),
        "accuracy": float(accuracy_score(y_true, predictions)),
        "precision": float(
            precision_score(y_true, predictions, zero_division=0)
        ),
        "recall": float(
            recall_score(y_true, predictions, zero_division=0)
        ),
        "f1": float(f1_score(y_true, predictions, zero_division=0)),
        "roc_auc": float(roc_auc_score(y_true, probabilities)),
        "pr_auc": float(average_precision_score(y_true, probabilities)),
        "true_negative": int(tn),
        "false_positive": int(fp),
        "false_negative": int(fn),
        "true_positive": int(tp),
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("[1/5] Loading data and tuned model...")
    X_train, X_test, y_train, y_test = load_data()
    model = joblib.load(MODEL_PATH)

    print(f"Train rows: {len(X_train)}")
    print(f"Test rows: {len(X_test)}")
    print(f"Train failure rate: {y_train.mean():.4%}")
    print(f"Test failure rate: {y_test.mean():.4%}")

    print("\n[2/5] Generating out-of-fold probabilities on TRAIN...")
    cv = StratifiedKFold(
        n_splits=N_SPLITS,
        shuffle=True,
        random_state=RANDOM_STATE,
    )

    train_oof_probabilities = cross_val_predict(
        model,
        X_train,
        y_train,
        cv=cv,
        method="predict_proba",
        n_jobs=-1,
    )[:, 1]

    print("\n[3/5] Selecting threshold using TRAIN OOF only...")
    best_threshold, threshold_results = choose_threshold(
        y_train,
        train_oof_probabilities,
    )

    print(f"Selected threshold: {best_threshold:.2f}")
    print(
        "Best TRAIN OOF F1: "
        f"{threshold_results['f1'].max():.4f}"
    )

    print("\n[4/5] Evaluating TEST once...")
    # The fitted tuned pipeline was refit on all training rows by GridSearchCV.
    test_probabilities = model.predict_proba(X_test)[:, 1]

    result_050 = evaluate_at_threshold(
        y_test, test_probabilities, 0.50
    )
    result_tuned = evaluate_at_threshold(
        y_test, test_probabilities, best_threshold
    )

    print("\nTEST results:")
    print(pd.DataFrame([
        {"setting": "Threshold 0.50", **result_050},
        {"setting": f"Tuned threshold {best_threshold:.2f}", **result_tuned},
    ]).to_string(index=False))

    print("\n[5/5] Saving evaluation artifacts...")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    threshold_path = (
        OUTPUT_DIR / f"tuned_rf_threshold_oof_{timestamp}.csv"
    )
    threshold_results.to_csv(
        threshold_path, index=False, encoding="utf-8-sig"
    )

    comparison = pd.DataFrame([
        {"setting": "Threshold 0.50", **result_050},
        {"setting": f"Tuned threshold {best_threshold:.2f}", **result_tuned},
    ])
    comparison_path = (
        OUTPUT_DIR / f"tuned_rf_test_comparison_{timestamp}.csv"
    )
    comparison.to_csv(
        comparison_path, index=False, encoding="utf-8-sig"
    )

    summary = {
        "experiment": "Final Test Evaluation - Tuned Random Forest",
        "model_path": str(MODEL_PATH.relative_to(BASE_DIR)),
        "dataset": str(DATA_PATH.relative_to(BASE_DIR)),
        "random_state": RANDOM_STATE,
        "test_size": TEST_SIZE,
        "cv": f"StratifiedKFold(n_splits={N_SPLITS}, shuffle=True)",
        "threshold_selection": "Maximum F1 on TRAIN out-of-fold probabilities",
        "selected_threshold": best_threshold,
        "train_oof_best_f1": float(threshold_results["f1"].max()),
        "test_results_threshold_0_50": result_050,
        "test_results_selected_threshold": result_tuned,
        "test_evaluated_once": True,
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "threshold_results_path": str(threshold_path.relative_to(BASE_DIR)),
        "test_comparison_path": str(comparison_path.relative_to(BASE_DIR)),
    }

    summary_path = (
        OUTPUT_DIR / f"tuned_rf_test_summary_{timestamp}.json"
    )
    with summary_path.open("w", encoding="utf-8") as file:
        json.dump(summary, file, ensure_ascii=False, indent=4)

    print("\nSaved:")
    print(f"  {threshold_path}")
    print(f"  {comparison_path}")
    print(f"  {summary_path}")
    print("\nThe test set was not used to select the threshold.")


if __name__ == "__main__":
    main()
