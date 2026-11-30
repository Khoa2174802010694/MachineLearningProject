"""
Reset dữ liệu vận hành của SmartMaintenancePlanning.
- Tự sao lưu database trước khi xóa.
- Giữ nguyên cấu trúc bảng và database file.
- Chỉ xóa dữ liệu trong 4 bảng nghiệp vụ đã xác định.
"""

from pathlib import Path
from datetime import datetime
import shutil
import sqlite3
import sys

PROJECT_DIR = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT_DIR / "database" / "machine_management.db"

TABLES_TO_CLEAR = (
    "maintenance_records",
    "prediction_history",
    "machine_risk_profiles",
    "machines",
)

def main():
    if not DB_PATH.exists():
        print(f"KHONG TIM THAY DATABASE: {DB_PATH}")
        sys.exit(1)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = DB_PATH.parent / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    backup_path = backup_dir / f"machine_management_before_reset_{timestamp}.db"

    print("=" * 65)
    print("RESET DU LIEU SMART MAINTENANCE PLANNING")
    print("=" * 65)
    print(f"Database: {DB_PATH}")
    print("Cac bang se xoa du lieu:")
    for table in TABLES_TO_CLEAR:
        print(f"  - {table}")
    print("\nCau truc bang, model, dataset va cac file khac se duoc giu nguyen.")
    print(f"Ban sao luu se tao tai:\n{backup_path}")

    confirm = input(
        "\nNhap CHAC CHAN XOA để xác nhận (phân biệt chữ hoa/thường): "
    ).strip()
    if confirm != "CHAC CHAN XOA":
        print("Da huy. Khong co du lieu nao bi thay doi.")
        return

    # Đảm bảo database không đang bị ứng dụng sử dụng.
    try:
        shutil.copy2(DB_PATH, backup_path)
    except Exception as exc:
        print(f"Khong the tao backup. DUNG LAI: {exc}")
        sys.exit(1)

    connection = sqlite3.connect(DB_PATH)
    try:
        connection.execute("PRAGMA foreign_keys = OFF")
        connection.execute("BEGIN IMMEDIATE")

        existing_tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master "
                "WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        }

        missing = set(TABLES_TO_CLEAR) - existing_tables
        if missing:
            raise RuntimeError(
                "Khong tim thay cac bang bat buoc: " + ", ".join(sorted(missing))
                + ". Da rollback; hay kiem tra dung file database."
            )

        before_counts = {}
        for table in TABLES_TO_CLEAR:
            before_counts[table] = connection.execute(
                f'SELECT COUNT(*) FROM "{table}"'
            ).fetchone()[0]

        for table in TABLES_TO_CLEAR:
            connection.execute(f'DELETE FROM "{table}"')

        # Reset ID tự tăng cho các bảng vừa làm sạch.
        sequence_exists = connection.execute(
            "SELECT 1 FROM sqlite_master "
            "WHERE type='table' AND name='sqlite_sequence'"
        ).fetchone()
        if sequence_exists:
            placeholders = ",".join("?" for _ in TABLES_TO_CLEAR)
            connection.execute(
                f"DELETE FROM sqlite_sequence WHERE name IN ({placeholders})",
                TABLES_TO_CLEAR,
            )

        connection.commit()

        print("\nHOAN TAT. So ban ghi da xoa:")
        for table, count in before_counts.items():
            print(f"  {table}: {count}")
        print("\nDa giu nguyen schema va tao backup thanh cong.")
        print(f"Backup: {backup_path}")

    except Exception as exc:
        connection.rollback()
        print(f"\nLOI: {exc}")
        print("Da rollback transaction. Du lieu chua bi xoa mot phan.")
        print(f"Ban sao luu: {backup_path}")
        sys.exit(1)
    finally:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.close()

if __name__ == "__main__":
    main()
