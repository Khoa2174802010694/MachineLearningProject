"""
Diagnose machine probabilities used by Maintenance Planning.

Run from the project root:
    python scripts/diagnose_planning_probabilities.py

This script is read-only. It does not update SQLite or model files.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Make the project root importable when this script is launched from scripts/.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd

from src.database import get_connection
from src.risk_explanation import predict_failure_probabilities


QUERY = """
SELECT
    m.id AS machine_id,
    m.machine_code,
    m.machine_name,
    m.machine_type,
    p.id AS prediction_id,
    p.air_temperature,
    p.process_temperature,
    p.rotational_speed,
    p.torque,
    p.tool_wear,
    p.failure_probability AS stored_probability,
    p.predicted_failure AS stored_prediction,
    p.threshold AS stored_threshold,
    p.model_name AS stored_model,
    p.created_at AS prediction_created_at
FROM machines AS m
INNER JOIN machine_risk_profiles AS rp
    ON rp.machine_id = m.id
INNER JOIN prediction_history AS p
    ON p.id = (
        SELECT p2.id
        FROM prediction_history AS p2
        WHERE p2.machine_id = m.id
        ORDER BY p2.created_at DESC, p2.id DESC
        LIMIT 1
    )
WHERE m.status != 'inactive'
ORDER BY m.machine_code
"""


def main() -> None:
    with get_connection() as connection:
        rows = connection.execute(QUERY).fetchall()

    if not rows:
        print("No eligible machines found.")
        return

    data = pd.DataFrame([dict(row) for row in rows])

    feature_columns = {
        "Type": "machine_type",
        "Air temperature [K]": "air_temperature",
        "Process temperature [K]": "process_temperature",
        "Rotational speed [rpm]": "rotational_speed",
        "Torque [Nm]": "torque",
        "Tool wear [min]": "tool_wear",
    }

    features = pd.DataFrame({
        model_col: data[db_col]
        for model_col, db_col in feature_columns.items()
    })

    print("=" * 88)
    print("MAINTENANCE PLANNING PROBABILITY DIAGNOSTIC")
    print("Read-only: SQLite and model files will not be modified.")
    print("=" * 88)

    print("\n[1] Input values sent to the tuned model")
    display_columns = [
        "machine_code", "machine_type", "air_temperature",
        "process_temperature", "rotational_speed", "torque", "tool_wear",
        "stored_probability", "stored_prediction", "stored_model",
        "prediction_created_at",
    ]
    print(data[display_columns].to_string(index=False))

    print("\n[2] Missing-value check")
    print(features.isna().sum().to_string())

    print("\n[3] Current tuned-model probabilities")
    probabilities = predict_failure_probabilities(features)
    data["current_model_probability"] = probabilities

    comparison = data[[
        "machine_code",
        "stored_probability",
        "current_model_probability",
        "stored_prediction",
        "stored_model",
    ]].copy()

    comparison["stored_probability_pct"] = (
        comparison["stored_probability"] * 100
    ).round(4)
    comparison["current_probability_pct"] = (
        comparison["current_model_probability"] * 100
    ).round(4)

    print(comparison[[
        "machine_code",
        "stored_probability_pct",
        "current_probability_pct",
        "stored_prediction",
        "stored_model",
    ]].to_string(index=False))

    print("\n[4] Input compatibility checks")
    allowed_types = {"L", "M", "H"}
    numeric_fields = [
        "air_temperature", "process_temperature",
        "rotational_speed", "torque", "tool_wear",
    ]

    for _, row in data.iterrows():
        issues = []
        if row["machine_type"] not in allowed_types:
            issues.append(
                f"machine_type={row['machine_type']!r} is not one of L/M/H"
            )

        for field in numeric_fields:
            value = row[field]
            if pd.isna(value):
                issues.append(f"{field} is NULL")
            elif not isinstance(value, (int, float)):
                issues.append(f"{field} is not numeric")

        probability = float(
            data.loc[data["machine_id"] == row["machine_id"],
                     "current_model_probability"].iloc[0]
        )
        if probability == 0.0:
            issues.append(
                "model returned exactly 0.0; inspect feature values and model leaves"
            )

        print(
            f"{row['machine_code']}: "
            + ("; ".join(issues) if issues else "basic checks passed")
        )

    print("\nDiagnostic completed. No records were changed.")


if __name__ == "__main__":
    main()
