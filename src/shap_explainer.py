"""
Reusable SHAP explainer for the Smart Maintenance Planning project.

Expected model:
    sklearn Pipeline with steps named "preprocessor" and "classifier".

Public API:
    load_shap_explainer(model_path)
    explainer.explain_global(X, sample_size=1000, random_state=42)
    explainer.explain_instance(X_one_row)

SHAP values explain model behavior, not physical causality.
"""

from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import shap


class RandomForestShapExplainer:
    """SHAP wrapper around a fitted preprocessing + tree-classifier pipeline."""

    def __init__(self, pipeline: Any):
        if not hasattr(pipeline, "named_steps"):
            raise TypeError("Model must be a fitted sklearn Pipeline.")

        steps = pipeline.named_steps
        if "preprocessor" not in steps:
            raise KeyError("Pipeline step 'preprocessor' was not found.")
        if "classifier" not in steps:
            raise KeyError("Pipeline step 'classifier' was not found.")

        self.pipeline = pipeline
        self.preprocessor = steps["preprocessor"]
        self.classifier = steps["classifier"]
        self.tree_explainer = shap.TreeExplainer(self.classifier)
        self.feature_names = self._get_feature_names()

    def _get_feature_names(self) -> list[str]:
        try:
            return [str(name) for name in self.preprocessor.get_feature_names_out()]
        except Exception:
            return []

    @staticmethod
    def _validate_input(X: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(X, pd.DataFrame):
            raise TypeError("X must be a pandas DataFrame.")
        if X.empty:
            raise ValueError("X is empty.")
        if not X.columns.is_unique:
            raise ValueError("X contains duplicate column names.")
        return X.copy()

    def transform(self, X: pd.DataFrame) -> pd.DataFrame:
        X = self._validate_input(X)
        transformed = self.preprocessor.transform(X)
        if hasattr(transformed, "toarray"):
            transformed = transformed.toarray()
        transformed = np.asarray(transformed)

        names = self.feature_names or [
            f"feature_{i}" for i in range(transformed.shape[1])
        ]
        if transformed.shape[1] != len(names):
            raise ValueError("Transformed feature count does not match feature names.")

        return pd.DataFrame(transformed, columns=names, index=X.index)

    @staticmethod
    def _positive_class_values(raw_values: Any, n_features: int) -> np.ndarray:
        if isinstance(raw_values, list):
            if len(raw_values) >= 2:
                values = np.asarray(raw_values[1])
            elif len(raw_values) == 1:
                values = np.asarray(raw_values[0])
            else:
                raise ValueError("SHAP returned an empty list.")
        else:
            values = np.asarray(raw_values)
            if values.ndim == 3:
                if values.shape[-1] >= 2:
                    values = values[:, :, 1]
                elif values.shape[1] >= 2:
                    values = values[:, 1, :]
                else:
                    values = np.squeeze(values)

        if values.ndim != 2:
            raise ValueError(f"Expected 2D SHAP values; received {values.shape}.")
        if values.shape[1] != n_features:
            raise ValueError(
                "SHAP feature dimension does not match transformed data: "
                f"{values.shape[1]} vs {n_features}."
            )
        return values

    def _calculate(self, X_transformed: pd.DataFrame) -> np.ndarray:
        # XGBoost rejects feature names containing [, ] or <. Pass a NumPy
        # array; keep transformed feature names separately for display.
        raw_values = self.tree_explainer.shap_values(
            X_transformed.to_numpy(dtype=float),
            check_additivity=False,
        )
        return self._positive_class_values(raw_values, X_transformed.shape[1])

    def _positive_class_base_value(self) -> float | None:
        expected = np.asarray(self.tree_explainer.expected_value)
        if expected.ndim == 0:
            return float(expected)
        if expected.size >= 2:
            return float(expected.reshape(-1)[1])
        if expected.size == 1:
            return float(expected.reshape(-1)[0])
        return None

    @staticmethod
    def _original_value_for_transformed_feature(
        transformed_feature: str,
        original_row: pd.Series,
    ) -> Any:
        """
        Return an operator-readable original value instead of a scaled value.

        Numeric names look like:
            num__Torque [Nm]

        One-hot names look like:
            cat__Type_L
        """
        if transformed_feature.startswith("num__"):
            original_name = transformed_feature[len("num__"):]
            if original_name in original_row.index:
                return original_row[original_name]

        if transformed_feature.startswith("cat__"):
            encoded_name = transformed_feature[len("cat__"):]
            if "_" in encoded_name:
                original_name, category = encoded_name.rsplit("_", 1)
                if original_name in original_row.index:
                    actual_value = original_row[original_name]
                    return f"{original_name}={category}" if str(actual_value) == category else f"{original_name}!={category}"

        return None

    def explain_global(
        self,
        X: pd.DataFrame,
        sample_size: int | None = 1000,
        random_state: int = 42,
    ) -> dict[str, Any]:
        X = self._validate_input(X)
        if sample_size is not None and len(X) > sample_size:
            X = X.sample(n=sample_size, random_state=random_state)

        X_transformed = self.transform(X)
        shap_values = self._calculate(X_transformed)

        importance = pd.DataFrame({
            "feature": X_transformed.columns,
            "mean_absolute_shap": np.abs(shap_values).mean(axis=0),
        }).sort_values(
            "mean_absolute_shap", ascending=False
        ).reset_index(drop=True)
        importance.insert(0, "rank", range(1, len(importance) + 1))

        return {
            "X_transformed": X_transformed,
            "shap_values": shap_values,
            "feature_importance": importance,
            "base_value": self._positive_class_base_value(),
        }

    def explain_instance(self, X_one_row: pd.DataFrame) -> dict[str, Any]:
        X_one_row = self._validate_input(X_one_row)
        if len(X_one_row) != 1:
            raise ValueError("explain_instance expects exactly one row.")

        X_transformed = self.transform(X_one_row)
        shap_values = self._calculate(X_transformed)

        original_row = X_one_row.iloc[0]
        names = list(X_transformed.columns)
        contributions = pd.DataFrame({
            "feature": names,
            "feature_value": [
                self._original_value_for_transformed_feature(name, original_row)
                for name in names
            ],
            "shap_value": shap_values[0],
            "absolute_shap": np.abs(shap_values[0]),
        }).sort_values(
            "absolute_shap", ascending=False
        ).reset_index(drop=True)

        probabilities = self.pipeline.predict_proba(X_one_row)
        classes = list(getattr(self.classifier, "classes_", [0, 1]))
        positive_index = classes.index(1) if 1 in classes else -1

        return {
            "probability": float(probabilities[0, positive_index]),
            "prediction": int(self.pipeline.predict(X_one_row)[0]),
            "contributions": contributions,
            "base_value": self._positive_class_base_value(),
        }


def load_shap_explainer(
    model_path: str | Path,
) -> RandomForestShapExplainer:
    model_path = Path(model_path)
    if not model_path.exists():
        raise FileNotFoundError(f"Model file not found: {model_path}")
    return RandomForestShapExplainer(joblib.load(model_path))


# Backward-compatible alias for tree-based models beyond Random Forest.
TreeModelShapExplainer = RandomForestShapExplainer
