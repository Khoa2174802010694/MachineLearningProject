"""Persistence and data-integration helpers for machine risk profiles.

Requires the existing database module at ``src.database`` and the
``machine_risk_profiles`` table created by the database migration.

This module deliberately keeps risk-profile persistence separate from the
core machine/prediction/maintenance CRUD functions.
"""

from __future__ import annotations

import math
from typing import Any

from src.database import get_connection


def _validate_profile(
    criticality_level: int,
    failure_impact: float,
    currency_unit: str,
) -> tuple[int, float, str]:
    """Validate and normalize user-configured operational risk inputs."""
    if isinstance(criticality_level, bool):
        raise ValueError("criticality_level must be an integer from 1 to 5.")

    try:
        level = int(criticality_level)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "criticality_level must be an integer from 1 to 5."
        ) from exc

    if level != criticality_level or not 1 <= level <= 5:
        raise ValueError("criticality_level must be an integer from 1 to 5.")

    try:
        impact = float(failure_impact)
    except (TypeError, ValueError) as exc:
        raise ValueError("failure_impact must be numeric.") from exc

    if not math.isfinite(impact) or impact < 0:
        raise ValueError("failure_impact must be a finite, non-negative number.")

    unit = str(currency_unit).strip().upper()
    if not unit:
        raise ValueError("currency_unit cannot be blank.")

    return level, impact, unit


def save_risk_profile(
    machine_id: int,
    criticality_level: int,
    failure_impact: float,
    currency_unit: str = "VND",
) -> None:
    """Create or update the risk profile for one existing machine."""
    if isinstance(machine_id, bool):
        raise ValueError("machine_id must be a positive integer.")

    try:
        normalized_machine_id = int(machine_id)
    except (TypeError, ValueError) as exc:
        raise ValueError("machine_id must be a positive integer.") from exc

    if normalized_machine_id <= 0 or normalized_machine_id != machine_id:
        raise ValueError("machine_id must be a positive integer.")

    level, impact, unit = _validate_profile(
        criticality_level, failure_impact, currency_unit
    )

    with get_connection() as connection:
        machine = connection.execute(
            "SELECT id FROM machines WHERE id = ?",
            (normalized_machine_id,),
        ).fetchone()

        if machine is None:
            raise ValueError(
                f"Machine with id={normalized_machine_id} does not exist."
            )

        connection.execute(
            """
            INSERT INTO machine_risk_profiles (
                machine_id,
                criticality_level,
                failure_impact,
                currency_unit,
                updated_at
            )
            VALUES (?, ?, ?, ?, datetime('now', '+7 hours'))
            ON CONFLICT(machine_id) DO UPDATE SET
                criticality_level = excluded.criticality_level,
                failure_impact = excluded.failure_impact,
                currency_unit = excluded.currency_unit,
                updated_at = datetime('now', '+7 hours')
            """,
            (normalized_machine_id, level, impact, unit),
        )


def get_risk_profile(machine_id: int) -> dict[str, Any] | None:
    """Return one machine's configured risk profile, or None if absent."""
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT
                rp.machine_id,
                m.machine_code,
                m.machine_name,
                rp.criticality_level,
                rp.failure_impact,
                rp.currency_unit,
                rp.updated_at
            FROM machine_risk_profiles AS rp
            JOIN machines AS m ON m.id = rp.machine_id
            WHERE rp.machine_id = ?
            """,
            (machine_id,),
        ).fetchone()

    return dict(row) if row is not None else None


def get_machines_for_risk_assessment(
    include_inactive: bool = False,
) -> list[dict[str, Any]]:
    """Return configured machines with their latest saved prediction.

    Machines without a risk profile or without a saved prediction are omitted.
    The returned ``failure_probability`` is the model's stored probability in
    the [0, 1] range. It is not the binary thresholded prediction.
    """
    inactive_filter = "" if include_inactive else "AND m.status != 'inactive'"

    query = f"""
        SELECT
            m.id AS machine_id,
            m.machine_code,
            m.machine_name,
            m.machine_type,
            m.location,
            m.status AS machine_status,
            rp.criticality_level,
            rp.failure_impact,
            rp.currency_unit,
            p.id AS prediction_id,
            p.failure_probability,
            p.predicted_failure,
            p.threshold,
            p.model_name,
            p.created_at AS prediction_created_at
        FROM machines AS m
        JOIN machine_risk_profiles AS rp
            ON rp.machine_id = m.id
        JOIN prediction_history AS p
            ON p.id = (
                SELECT p2.id
                FROM prediction_history AS p2
                WHERE p2.machine_id = m.id
                ORDER BY p2.created_at DESC, p2.id DESC
                LIMIT 1
            )
        WHERE 1 = 1
        {inactive_filter}
        ORDER BY m.machine_code
    """

    with get_connection() as connection:
        rows = connection.execute(query).fetchall()

    return [dict(row) for row in rows]


def get_unconfigured_machines(
    include_inactive: bool = False,
) -> list[dict[str, Any]]:
    """List machines that do not yet have a risk profile."""
    inactive_filter = "" if include_inactive else "AND m.status != 'inactive'"

    query = f"""
        SELECT
            m.id AS machine_id,
            m.machine_code,
            m.machine_name,
            m.machine_type,
            m.location,
            m.status AS machine_status
        FROM machines AS m
        LEFT JOIN machine_risk_profiles AS rp
            ON rp.machine_id = m.id
        WHERE rp.machine_id IS NULL
        {inactive_filter}
        ORDER BY m.machine_code
    """

    with get_connection() as connection:
        rows = connection.execute(query).fetchall()

    return [dict(row) for row in rows]
