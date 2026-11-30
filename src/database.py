
import sqlite3
from pathlib import Path


# =====================================================
# 1. CẤU HÌNH DATABASE
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "database" / "machine_management.db"


def get_connection():
    """
    Tạo kết nối SQLite.
    Tự động tạo thư mục database nếu chưa tồn tại.
    """
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    # Migrate legacy UTC timestamps once. CREATE TABLE IF NOT EXISTS does not
    # change DEFAULT expressions in tables that already existed.
    _migrate_legacy_timestamps(connection)

    return connection


def _migrate_legacy_timestamps(connection):
    """
    Convert legacy UTC wall-clock timestamps to Vietnam time exactly once.

    The current project stores application timestamps as Vietnam local time
    (UTC+7). Older databases were created with SQLite CURRENT_TIMESTAMP
    defaults, which store UTC. A migration marker prevents double conversion.
    """
    connection.execute("""
        CREATE TABLE IF NOT EXISTS app_schema_migrations (
            migration_key TEXT PRIMARY KEY,
            applied_at TEXT NOT NULL
                DEFAULT (datetime('now', '+7 hours'))
        )
    """)

    legacy_columns = [
        ("prediction_history", "created_at"),
        ("machine_risk_profiles", "updated_at"),
        ("machines", "created_at"),
        ("maintenance_records", "created_at"),
    ]

    for table_name, column_name in legacy_columns:
        migration_key = f"vietnam_time_utc7_{table_name}_{column_name}"
        already_applied = connection.execute(
            "SELECT 1 FROM app_schema_migrations WHERE migration_key = ?",
            (migration_key,),
        ).fetchone()

        if already_applied:
            continue

        table_exists = connection.execute(
            """
            SELECT 1 FROM sqlite_master
            WHERE type = 'table' AND name = ?
            """,
            (table_name,),
        ).fetchone()

        if not table_exists:
            continue

        columns = {
            row["name"]
            for row in connection.execute(
                f"PRAGMA table_info({table_name})"
            ).fetchall()
        }
        if column_name not in columns:
            continue

        connection.execute(
            f"""
            UPDATE {table_name}
            SET {column_name} = datetime({column_name}, '+7 hours')
            WHERE {column_name} IS NOT NULL
            """
        )
        connection.execute(
            """
            INSERT INTO app_schema_migrations (migration_key)
            VALUES (?)
            """,
            (migration_key,),
        )

    connection.commit()


# =====================================================
# 2. KHỞI TẠO CÁC BẢNG
# =====================================================

def init_database():
    """
    Khởi tạo các bảng cần thiết cho hệ thống.
    Chỉ tạo bảng nếu chúng chưa tồn tại.
    """

    with get_connection() as connection:

        # -------------------------------------------------
        # BẢNG 1: THIẾT BỊ
        # -------------------------------------------------

        connection.execute("""
            CREATE TABLE IF NOT EXISTS machines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                machine_code TEXT NOT NULL UNIQUE,
                machine_name TEXT NOT NULL,

                machine_type TEXT NOT NULL
                    CHECK (machine_type IN ('L', 'M', 'H')),

                location TEXT,
                manufacturer TEXT,
                model_number TEXT,

                installation_date TEXT,

                status TEXT NOT NULL DEFAULT 'active'
                    CHECK (
                        status IN (
                            'active',
                            'maintenance',
                            'inactive'
                        )
                    ),

                notes TEXT,

                created_at TEXT NOT NULL DEFAULT (datetime('now', '+7 hours')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now', '+7 hours'))
            )
        """)

        # -------------------------------------------------
        # BẢNG 2: LỊCH SỬ DỰ ĐOÁN
        # -------------------------------------------------

        connection.execute("""
            CREATE TABLE IF NOT EXISTS prediction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                machine_id INTEGER,

                source TEXT NOT NULL DEFAULT 'manual'
                    CHECK (
                        source IN ('manual', 'csv', 'monitoring')
                    ),

                air_temperature REAL NOT NULL,
                process_temperature REAL NOT NULL,
                rotational_speed REAL NOT NULL,
                torque REAL NOT NULL,
                tool_wear REAL NOT NULL,

                failure_probability REAL NOT NULL,
                predicted_failure INTEGER NOT NULL
                    CHECK (predicted_failure IN (0, 1)),

                threshold REAL NOT NULL,
                model_name TEXT NOT NULL DEFAULT 'XGBoost',

                created_at TEXT NOT NULL DEFAULT (datetime('now', '+7 hours')),

                FOREIGN KEY (machine_id)
                    REFERENCES machines(id)
                    ON DELETE SET NULL
            )
        """)

        # -------------------------------------------------
        # BẢNG 3: PHIẾU BẢO TRÌ
        # -------------------------------------------------

        connection.execute("""
            CREATE TABLE IF NOT EXISTS maintenance_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,

                machine_id INTEGER NOT NULL,

                title TEXT NOT NULL,
                description TEXT,

                priority TEXT NOT NULL DEFAULT 'medium'
                    CHECK (
                        priority IN ('low', 'medium', 'high', 'critical')
                    ),

                status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (
                        status IN (
                            'pending',
                            'in_progress',
                            'completed',
                            'cancelled'
                        )
                    ),

                scheduled_date TEXT,
                completed_at TEXT,

                result_notes TEXT,

                created_at TEXT NOT NULL DEFAULT (datetime('now', '+7 hours')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now', '+7 hours')),

                FOREIGN KEY (machine_id)
                    REFERENCES machines(id)
                    ON DELETE CASCADE
            )
        """)

        # -------------------------------------------------
        # 3. INDEX TĂNG TỐC TRUY VẤN
        # -------------------------------------------------

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_prediction_machine
            ON prediction_history(machine_id)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_prediction_created
            ON prediction_history(created_at)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_maintenance_machine
            ON maintenance_records(machine_id)
        """)

        connection.commit()


# =====================================================
# 4. KIỂM TRA DATABASE
# =====================================================

def check_database():
    """
    Trả về danh sách các bảng hiện có trong database.
    Dùng để kiểm tra quá trình khởi tạo.
    """

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            ORDER BY name
        """).fetchall()

    return [row["name"] for row in rows]


# =====================================================
# 5. QUẢN LÝ THIẾT BỊ (CRUD)
# =====================================================

def add_machine(
    machine_code,
    machine_name,
    machine_type,
    location=None,
    manufacturer=None,
    model_number=None,
    installation_date=None,
    notes=None
):
    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO machines (
                machine_code,
                machine_name,
                machine_type,
                location,
                manufacturer,
                model_number,
                installation_date,
                notes,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now', '+7 hours'),
                    datetime('now', '+7 hours'))
        """, (
            machine_code.strip(),
            machine_name.strip(),
            machine_type,
            location,
            manufacturer,
            model_number,
            installation_date,
            notes
        ))

        return cursor.lastrowid


def get_all_machines(include_inactive=True):
    with get_connection() as connection:
        query = "SELECT * FROM machines"

        if not include_inactive:
            query += " WHERE status != 'inactive'"

        query += " ORDER BY created_at DESC"

        return connection.execute(query).fetchall()


def get_machine_by_id(machine_id):
    with get_connection() as connection:
        return connection.execute("""
            SELECT *
            FROM machines
            WHERE id = ?
        """, (machine_id,)).fetchone()


def update_machine(machine_id, **kwargs):
    allowed_fields = {
        "machine_code",
        "machine_name",
        "machine_type",
        "location",
        "manufacturer",
        "model_number",
        "installation_date",
        "status",
        "notes"
    }

    fields = {
        key: value
        for key, value in kwargs.items()
        if key in allowed_fields
    }

    if not fields:
        return False

    fields["updated_at"] = "datetime('now', '+7 hours')"

    set_clause = ", ".join(
        f"{key} = ?" if value != "datetime('now', '+7 hours')"
        else f"{key} = datetime('now', '+7 hours')"
        for key, value in fields.items()
    )

    values = [
        value for value in fields.values()
        if value != "datetime('now', '+7 hours')"
    ]

    values.append(machine_id)

    with get_connection() as connection:
        cursor = connection.execute(
            f"UPDATE machines SET {set_clause} WHERE id = ?",
            values
        )

        return cursor.rowcount > 0


def delete_machine(machine_id):
    """
    Ngừng theo dõi thiết bị thay vì xóa dữ liệu vĩnh viễn.
    Lịch sử dự đoán và bảo trì vẫn được giữ lại.
    """
    return update_machine(machine_id, status="inactive")


# =====================================================
# 6. LƯU VÀ TRUY VẤN LỊCH SỬ DỰ ĐOÁN
# =====================================================

def save_prediction(
    machine_id,
    input_data,
    probability,
    prediction,
    threshold,
    source="manual",
    model_name="XGBoost"
):
    """
    Lưu một lần dự đoán vào lịch sử.

    machine_id:
        ID thiết bị trong bảng machines.
        Có thể là None nếu dự đoán thử nghiệm.

    input_data:
        Dictionary chứa các thông số đầu vào.
    """

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO prediction_history (
                machine_id,
                source,
                air_temperature,
                process_temperature,
                rotational_speed,
                torque,
                tool_wear,
                failure_probability,
                predicted_failure,
                threshold,
                model_name,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now', '+7 hours'))
        """, (
            machine_id,
            source,
            float(input_data["Air temperature [K]"]),
            float(input_data["Process temperature [K]"]),
            float(input_data["Rotational speed [rpm]"]),
            float(input_data["Torque [Nm]"]),
            float(input_data["Tool wear [min]"]),
            float(probability),
            int(prediction),
            float(threshold),
            model_name
        ))

        return cursor.lastrowid


def get_prediction_history(machine_id=None, limit=100):
    """
    Lấy lịch sử dự đoán.
    Nếu machine_id=None, lấy lịch sử của toàn hệ thống.
    """

    with get_connection() as connection:

        if machine_id is None:
            rows = connection.execute("""
                SELECT
                    p.*,
                    m.machine_code,
                    m.machine_name
                FROM prediction_history p
                LEFT JOIN machines m
                    ON p.machine_id = m.id
                ORDER BY p.created_at DESC, p.id DESC
                LIMIT ?
            """, (limit,)).fetchall()

        else:
            rows = connection.execute("""
                SELECT
                    p.*,
                    m.machine_code,
                    m.machine_name
                FROM prediction_history p
                LEFT JOIN machines m
                    ON p.machine_id = m.id
                WHERE p.machine_id = ?
                ORDER BY p.created_at DESC, p.id DESC
                LIMIT ?
            """, (machine_id, limit)).fetchall()

        return rows


# =====================================================
# 7. QUẢN LÝ PHIẾU BẢO TRÌ
# =====================================================
def add_maintenance_record(
    machine_id,
    title,
    description=None,
    priority="medium",
    scheduled_date=None
):
    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO maintenance_records (
                machine_id,
                title,
                description,
                priority,
                scheduled_date,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, datetime('now', '+7 hours'),
                    datetime('now', '+7 hours'))
        """, (
            machine_id,
            title.strip(),
            description,
            priority,
            scheduled_date
        ))

        return cursor.lastrowid


def get_maintenance_records(
    machine_id=None,
    status=None,
    limit=500
):
    with get_connection() as connection:

        query = """
            SELECT
                r.*,
                m.machine_code,
                m.machine_name
            FROM maintenance_records r
            JOIN machines m
                ON r.machine_id = m.id
            WHERE 1 = 1
        """

        params = []

        if machine_id is not None:
            query += " AND r.machine_id = ?"
            params.append(machine_id)

        if status is not None:
            query += " AND r.status = ?"
            params.append(status)

        query += """
            ORDER BY
                CASE r.priority
                    WHEN 'critical' THEN 1
                    WHEN 'high' THEN 2
                    WHEN 'medium' THEN 3
                    ELSE 4
                END,
                r.created_at DESC
            LIMIT ?
        """

        params.append(limit)

        return connection.execute(
            query,
            params
        ).fetchall()


def update_maintenance_record(
    record_id,
    status=None,
    priority=None,
    scheduled_date=None,
    description=None,
    result_notes=None
):
    allowed_statuses = {
        "pending",
        "in_progress",
        "completed",
        "cancelled"
    }

    allowed_priorities = {
        "low",
        "medium",
        "high",
        "critical"
    }

    fields = {}
    values = []

    if status is not None:
        if status not in allowed_statuses:
            raise ValueError("Trạng thái bảo trì không hợp lệ.")

        fields["status"] = status

    if priority is not None:
        if priority not in allowed_priorities:
            raise ValueError("Mức ưu tiên không hợp lệ.")

        fields["priority"] = priority

    if scheduled_date is not None:
        fields["scheduled_date"] = scheduled_date

    if description is not None:
        fields["description"] = description

    if result_notes is not None:
        fields["result_notes"] = result_notes

    if not fields:
        return False

    set_clause = ", ".join(
        f"{field} = ?" for field in fields
    )

    values = list(fields.values())

    if status == "completed":
        # Chỉ ghi nhận thời điểm hoàn thành lần đầu.
        # Nếu phiếu đã hoàn thành, giữ nguyên completed_at khi chỉnh sửa.
        set_clause += (
            ", completed_at = COALESCE(completed_at, datetime('now', '+7 hours'))"
        )
    elif status is not None:
        # Khi chuyển khỏi trạng thái hoàn thành, xóa thời điểm hoàn thành.
        set_clause += ", completed_at = NULL"

    set_clause += ", updated_at = datetime('now', '+7 hours')"
    values.append(record_id)

    with get_connection() as connection:
        cursor = connection.execute(
            f"""
            UPDATE maintenance_records
            SET {set_clause}
            WHERE id = ?
            """,
            values
        )

        return cursor.rowcount > 0

# =====================================================
# 8. ĐỐI CHIẾU DỰ ĐOÁN TRƯỚC VÀ SAU BẢO TRÌ
# =====================================================

def get_maintenance_comparison(maintenance_record):
    """
    Lấy lần dự đoán gần nhất trước khi phiếu hoàn thành và
    lần đánh giá đầu tiên tại/sau thời điểm hoàn thành.

    maintenance_record có thể là sqlite3.Row hoặc dict.
    Trả về {"before": row, "after": row}; nếu không có bản ghi
    trước thời điểm hoàn thành thì trả về None.

    Không lọc theo source vì dự đoán trước/sau có thể đến từ
    các luồng khác nhau (ví dụ manual và monitoring).
    """
    if maintenance_record is None:
        return None

    record = dict(maintenance_record)
    machine_id = record.get("machine_id")
    completed_at = record.get("completed_at")

    if machine_id is None or not completed_at:
        return None

    with get_connection() as connection:
        before = connection.execute(
            """
            SELECT *
            FROM prediction_history
            WHERE machine_id = ?
              AND created_at < ?
            ORDER BY created_at DESC, id DESC
            LIMIT 1
            """,
            (machine_id, completed_at),
        ).fetchone()

        if before is None:
            return None

        after = connection.execute(
            """
            SELECT *
            FROM prediction_history
            WHERE machine_id = ?
              AND created_at >= ?
            ORDER BY created_at ASC, id ASC
            LIMIT 1
            """,
            (machine_id, completed_at),
        ).fetchone()

    return {
        "before": before,
        "after": after,
    }
