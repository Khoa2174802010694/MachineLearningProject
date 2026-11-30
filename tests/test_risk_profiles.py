"""Integration tests for src.risk_profiles using an isolated SQLite database."""

from contextlib import contextmanager
import sqlite3

import pytest

import src.risk_profiles as risk_profiles


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    """Patch risk_profiles to use a temporary DB, never the project database."""
    database_path = tmp_path / "test_machine_management.db"

    with sqlite3.connect(database_path) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(
            """
            CREATE TABLE machines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_code TEXT NOT NULL UNIQUE,
                machine_name TEXT NOT NULL,
                machine_type TEXT NOT NULL DEFAULT 'L',
                location TEXT,
                status TEXT NOT NULL DEFAULT 'active'
            );

            CREATE TABLE prediction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                machine_id INTEGER,
                failure_probability REAL NOT NULL,
                predicted_failure INTEGER NOT NULL DEFAULT 0,
                threshold REAL NOT NULL DEFAULT 0.5,
                model_name TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (machine_id) REFERENCES machines(id)
            );

            CREATE TABLE machine_risk_profiles (
                machine_id INTEGER PRIMARY KEY,
                criticality_level INTEGER NOT NULL DEFAULT 3
                    CHECK (criticality_level BETWEEN 1 AND 5),
                failure_impact REAL NOT NULL DEFAULT 0
                    CHECK (failure_impact >= 0),
                currency_unit TEXT NOT NULL DEFAULT 'VND',
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (machine_id) REFERENCES machines(id)
                    ON DELETE CASCADE
            );
            """
        )

    @contextmanager
    def test_connection():
        connection = sqlite3.connect(database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    monkeypatch.setattr(risk_profiles, "get_connection", test_connection)

    def add_machine(code, name=None, status="active"):
        with test_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO machines (
                    machine_code, machine_name, machine_type, location, status
                )
                VALUES (?, ?, 'L', 'Workshop A', ?)
                """,
                (code, name or code, status),
            )
            return cursor.lastrowid

    def add_prediction(machine_id, probability, created_at, model="Random Forest"):
        with test_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO prediction_history (
                    machine_id, failure_probability, predicted_failure,
                    threshold, model_name, created_at
                )
                VALUES (?, ?, ?, 0.45, ?, ?)
                """,
                (machine_id, probability, int(probability >= 0.45), model, created_at),
            )
            return cursor.lastrowid

    return {
        "path": database_path,
        "add_machine": add_machine,
        "add_prediction": add_prediction,
    }


def test_save_and_get_risk_profile(isolated_database):
    machine_id = isolated_database["add_machine"]("MACHINE-001", "CNC 01")

    risk_profiles.save_risk_profile(
        machine_id, criticality_level=4, failure_impact=12500000, currency_unit="vnd"
    )

    profile = risk_profiles.get_risk_profile(machine_id)

    assert profile is not None
    assert profile["machine_id"] == machine_id
    assert profile["machine_code"] == "MACHINE-001"
    assert profile["machine_name"] == "CNC 01"
    assert profile["criticality_level"] == 4
    assert profile["failure_impact"] == 12500000
    assert profile["currency_unit"] == "VND"


def test_save_risk_profile_updates_existing_profile(isolated_database):
    machine_id = isolated_database["add_machine"]("MACHINE-002")

    risk_profiles.save_risk_profile(machine_id, 2, 1000000, "VND")
    risk_profiles.save_risk_profile(machine_id, 5, 9000000, "usd")

    profile = risk_profiles.get_risk_profile(machine_id)

    assert profile["criticality_level"] == 5
    assert profile["failure_impact"] == 9000000
    assert profile["currency_unit"] == "USD"


def test_get_risk_profile_returns_none_when_not_configured(isolated_database):
    machine_id = isolated_database["add_machine"]("MACHINE-003")

    assert risk_profiles.get_risk_profile(machine_id) is None


@pytest.mark.parametrize("level", [0, 6, 2.5, True, "abc"])
def test_save_risk_profile_rejects_invalid_criticality(isolated_database, level):
    machine_id = isolated_database["add_machine"]("MACHINE-004")

    with pytest.raises(ValueError, match="criticality_level"):
        risk_profiles.save_risk_profile(machine_id, level, 1000)


@pytest.mark.parametrize("impact", [-1, float("nan"), float("inf"), "not-a-number"])
def test_save_risk_profile_rejects_invalid_failure_impact(isolated_database, impact):
    machine_id = isolated_database["add_machine"]("MACHINE-005")

    with pytest.raises(ValueError, match="failure_impact"):
        risk_profiles.save_risk_profile(machine_id, 3, impact)


def test_save_risk_profile_rejects_unknown_machine(isolated_database):
    with pytest.raises(ValueError, match="does not exist"):
        risk_profiles.save_risk_profile(9999, 3, 1000)


def test_get_machines_for_risk_assessment_uses_latest_prediction(isolated_database):
    machine_id = isolated_database["add_machine"]("MACHINE-006")
    risk_profiles.save_risk_profile(machine_id, 4, 5000000)
    isolated_database["add_prediction"](
        machine_id, 0.20, "2026-11-27 09:00:00", "Old Model"
    )
    latest_id = isolated_database["add_prediction"](
        machine_id, 0.70, "2026-11-28 09:00:00", "Random Forest"
    )

    machines = risk_profiles.get_machines_for_risk_assessment()

    assert len(machines) == 1
    assert machines[0]["machine_id"] == machine_id
    assert machines[0]["prediction_id"] == latest_id
    assert machines[0]["failure_probability"] == pytest.approx(0.70)
    assert machines[0]["model_name"] == "Random Forest"
    assert machines[0]["criticality_level"] == 4


def test_risk_assessment_omits_machine_without_profile(isolated_database):
    machine_id = isolated_database["add_machine"]("MACHINE-007")
    isolated_database["add_prediction"](machine_id, 0.8, "2026-11-28 10:00:00")

    assert risk_profiles.get_machines_for_risk_assessment() == []


def test_risk_assessment_omits_machine_without_prediction(isolated_database):
    machine_id = isolated_database["add_machine"]("MACHINE-008")
    risk_profiles.save_risk_profile(machine_id, 3, 2000000)

    assert risk_profiles.get_machines_for_risk_assessment() == []


def test_inactive_machines_are_excluded_by_default(isolated_database):
    machine_id = isolated_database["add_machine"](
        "MACHINE-009", status="inactive"
    )
    risk_profiles.save_risk_profile(machine_id, 3, 2000000)
    isolated_database["add_prediction"](machine_id, 0.6, "2026-11-28 11:00:00")

    assert risk_profiles.get_machines_for_risk_assessment() == []
    included = risk_profiles.get_machines_for_risk_assessment(include_inactive=True)
    assert len(included) == 1
    assert included[0]["machine_id"] == machine_id


def test_get_unconfigured_machines_lists_only_machines_without_profile(
    isolated_database,
):
    configured_id = isolated_database["add_machine"]("MACHINE-010")
    unconfigured_id = isolated_database["add_machine"]("MACHINE-011")
    risk_profiles.save_risk_profile(configured_id, 3, 1000000)

    unconfigured = risk_profiles.get_unconfigured_machines()

    assert [item["machine_id"] for item in unconfigured] == [unconfigured_id]


def test_get_unconfigured_machines_can_include_inactive(isolated_database):
    active_id = isolated_database["add_machine"]("MACHINE-012")
    inactive_id = isolated_database["add_machine"](
        "MACHINE-013", status="inactive"
    )

    default_result = risk_profiles.get_unconfigured_machines()
    all_result = risk_profiles.get_unconfigured_machines(include_inactive=True)

    assert [item["machine_id"] for item in default_result] == [active_id]
    assert {item["machine_id"] for item in all_result} == {active_id, inactive_id}
