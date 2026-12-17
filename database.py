"""SQLite storage for WIFI_DESKTOP.

Run once from the project folder:
    python database.py init

The database is created at: data/wifi_risk.db
Only Python's standard library is required.
"""

from __future__ import annotations

import json
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "wifi_risk.db"

FEATURE_COLUMNS = (
    "kenh",
    "cuong_do_dbm",
    "so_beacon",
    "pmf_ho_tro",
    "pmf_bat_buoc",
    "co_wps",
    "mang_mo",
    "wep",
    "wpa1",
    "wpa2",
    "wpa3",
    "tkip",
    "ccmp",
    "evil_twin",
)
RISK_LABELS = ("thap", "trung_binh", "cao")


def get_connection() -> sqlite3.Connection:
    """Open a database connection and enable foreign-key checks."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db() -> Path:
    """Create all tables. Safe to run repeatedly."""
    with get_connection() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS scan_sessions (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                lab_range       TEXT NOT NULL,
                source          TEXT NOT NULL DEFAULT 'manual',
                operator        TEXT,
                started_at      TEXT NOT NULL,
                note            TEXT
            );

            CREATE TABLE IF NOT EXISTS ap_observations (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id      INTEGER,
                ssid            TEXT NOT NULL DEFAULT '',
                bssid           TEXT NOT NULL,
                kenh            REAL,
                cuong_do_dbm    REAL,
                so_beacon       REAL,
                pmf_ho_tro      INTEGER,
                pmf_bat_buoc    INTEGER,
                co_wps          INTEGER,
                mang_mo         INTEGER,
                wep             INTEGER,
                wpa1            INTEGER,
                wpa2            INTEGER,
                wpa3            INTEGER,
                tkip            INTEGER,
                ccmp            INTEGER,
                evil_twin       INTEGER,
                nhan_rui_ro     TEXT CHECK (
                    nhan_rui_ro IS NULL OR nhan_rui_ro IN ('thap','trung_binh','cao')
                ),
                nguon_nhan      TEXT,
                ly_do_nhan      TEXT,
                observed_at     TEXT NOT NULL,
                raw_json        TEXT,
                FOREIGN KEY (session_id) REFERENCES scan_sessions(id) ON DELETE SET NULL
            );

            CREATE INDEX IF NOT EXISTS idx_ap_bssid ON ap_observations(bssid);
            CREATE INDEX IF NOT EXISTS idx_ap_label ON ap_observations(nhan_rui_ro);

            CREATE TABLE IF NOT EXISTS predictions (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                observation_id  INTEGER,
                ssid            TEXT NOT NULL DEFAULT '',
                bssid           TEXT NOT NULL DEFAULT '',
                predicted_label TEXT NOT NULL CHECK (
                    predicted_label IN ('thap','trung_binh','cao')
                ),
                model_version   TEXT,
                predicted_at    TEXT NOT NULL,
                features_json   TEXT NOT NULL,
                explanation     TEXT,
                FOREIGN KEY (observation_id) REFERENCES ap_observations(id) ON DELETE SET NULL
            );

            CREATE TABLE IF NOT EXISTS training_runs (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                model_name      TEXT NOT NULL,
                train_count     INTEGER NOT NULL,
                test_count      INTEGER NOT NULL,
                accuracy        REAL,
                precision_macro REAL,
                recall_macro    REAL,
                f1_macro        REAL,
                random_seed     INTEGER,
                model_path      TEXT,
                metrics_json    TEXT,
                trained_at      TEXT NOT NULL
            );
            """
        )
    return DB_PATH


def create_session(
    lab_range: str,
    source: str = "manual",
    operator: str | None = None,
    note: str | None = None,
) -> int:
    """Create a scan session and return its ID."""
    if not lab_range.strip():
        raise ValueError("lab_range không được để trống")
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO scan_sessions (lab_range, source, operator, started_at, note)
               VALUES (?, ?, ?, ?, ?)""",
            (lab_range.strip(), source, operator, datetime.now().isoformat(timespec="seconds"), note),
        )
        return int(cursor.lastrowid)


def save_observation(
    *,
    bssid: str,
    ssid: str = "",
    session_id: int | None = None,
    features: dict[str, Any] | None = None,
    label: str | None = None,
    label_source: str | None = None,
    label_reason: str | None = None,
    raw_data: dict[str, Any] | None = None,
) -> int:
    """Save one AP observation and return its ID.

    `features` uses the same 14 keys as du_doan.py. Labels are optional until
    a human/rule-based labeling step confirms them.
    """
    if not bssid.strip():
        raise ValueError("BSSID không được để trống")
    if label is not None and label not in RISK_LABELS:
        raise ValueError(f"Nhãn phải thuộc: {', '.join(RISK_LABELS)}")

    values = features or {}
    unknown = set(values) - set(FEATURE_COLUMNS)
    if unknown:
        raise ValueError("Đặc trưng không hợp lệ: " + ", ".join(sorted(unknown)))

    columns = ["session_id", "ssid", "bssid", *FEATURE_COLUMNS,
               "nhan_rui_ro", "nguon_nhan", "ly_do_nhan", "observed_at", "raw_json"]
    row = [session_id, ssid.strip(), bssid.strip().upper()]
    row.extend(values.get(column) for column in FEATURE_COLUMNS)
    row.extend([
        label,
        label_source,
        label_reason,
        datetime.now().isoformat(timespec="seconds"),
        json.dumps(raw_data, ensure_ascii=False) if raw_data is not None else None,
    ])
    placeholders = ", ".join("?" for _ in columns)
    with get_connection() as conn:
        cursor = conn.execute(
            f"INSERT INTO ap_observations ({', '.join(columns)}) VALUES ({placeholders})",
            row,
        )
        return int(cursor.lastrowid)


def save_prediction(
    *,
    predicted_label: str,
    features: dict[str, Any],
    ssid: str = "",
    bssid: str = "",
    observation_id: int | None = None,
    model_version: str | None = None,
    explanation: str | None = None,
) -> int:
    """Save a model prediction separately from the human-assigned label."""
    if predicted_label not in RISK_LABELS:
        raise ValueError(f"Nhãn dự đoán phải thuộc: {', '.join(RISK_LABELS)}")
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO predictions
               (observation_id, ssid, bssid, predicted_label, model_version,
                predicted_at, features_json, explanation)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                observation_id, ssid, bssid.upper(), predicted_label, model_version,
                datetime.now().isoformat(timespec="seconds"),
                json.dumps(features, ensure_ascii=False), explanation,
            ),
        )
        return int(cursor.lastrowid)


def save_training_run(
    *,
    model_name: str,
    train_count: int,
    test_count: int,
    metrics: dict[str, Any],
    random_seed: int = 42,
    model_path: str | None = None,
) -> int:
    """Record evaluation metrics for one training run."""
    with get_connection() as conn:
        cursor = conn.execute(
            """INSERT INTO training_runs
               (model_name, train_count, test_count, accuracy, precision_macro,
                recall_macro, f1_macro, random_seed, model_path, metrics_json, trained_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                model_name, train_count, test_count,
                metrics.get("accuracy"), metrics.get("precision_macro"),
                metrics.get("recall_macro"), metrics.get("f1_macro"),
                random_seed, model_path,
                json.dumps(metrics, ensure_ascii=False),
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        return int(cursor.lastrowid)


def get_summary() -> dict[str, Any]:
    """Return simple counts for the report screen."""
    with get_connection() as conn:
        sessions = conn.execute("SELECT COUNT(*) FROM scan_sessions").fetchone()[0]
        aps = conn.execute("SELECT COUNT(*) FROM ap_observations").fetchone()[0]
        labeled = conn.execute(
            "SELECT COUNT(*) FROM ap_observations WHERE nhan_rui_ro IS NOT NULL"
        ).fetchone()[0]
        predictions = conn.execute("SELECT COUNT(*) FROM predictions").fetchone()[0]
        return {
            "so_phien_quet": sessions,
            "so_ap_quan_sat": aps,
            "so_ap_da_gan_nhan": labeled,
            "so_lan_du_doan": predictions,
        }

def list_aps() -> None:
    """Hien thi day du thong tin cac AP."""
    columns = ", ".join(FEATURE_COLUMNS)

    with get_connection() as conn:
        aps = conn.execute(
            f"""SELECT id, ssid, bssid, {columns}, nhan_rui_ro
                FROM ap_observations
                ORDER BY id"""
        ).fetchall()

    for ap in aps:
        print("\n------------------------------")
        for key in ap.keys():
            print(f"{key}: {ap[key]}")


def get_prediction_history():
    """Lay lich su du doan Wi-Fi."""
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, ssid, bssid, predicted_label,
                   model_version, predicted_at
            FROM predictions
            ORDER BY id DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def label_pending() -> None:
    """Gan nhan rui ro cho cac AP chua co nhan."""
    with get_connection() as conn:
        aps = conn.execute(
            """SELECT id, ssid, bssid, kenh, cuong_do_dbm
               FROM ap_observations
               WHERE nhan_rui_ro IS NULL
               ORDER BY id"""
        ).fetchall()

    if not aps:
        print("Khong con AP nao can gan nhan.")
        return

    for ap in aps:
        print("\n------------------------------")
        print("ID:", ap["id"])
        print("SSID:", ap["ssid"] or "(An)")
        print("BSSID:", ap["bssid"])
        print("Kenh:", ap["kenh"])
        print("Cuong do:", ap["cuong_do_dbm"])

        print("\nChon nhan rui ro:")
        print("1. Thap")
        print("2. Trung binh")
        print("3. Cao")
        print("0. Bo qua")

        choice = input("Nhap lua chon: ").strip()

        labels = {
            "1": "thap",
            "2": "trung_binh",
            "3": "cao"
        }

        if choice == "0":
            continue

        if choice not in labels:
            print("Lua chon khong hop le, bo qua AP nay.")
            continue

        reason = input("Ly do gan nhan: ").strip()

        with get_connection() as conn:
            conn.execute(
                """UPDATE ap_observations
                   SET nhan_rui_ro = ?,
                       nguon_nhan = 'human',
                       ly_do_nhan = ?
                   WHERE id = ?""",
                (labels[choice], reason, ap["id"])
            )

        print("Da luu nhan:", labels[choice])

    print("\nDa hoan thanh gan nhan.")



def main() -> None:
    command = sys.argv[1] if len(sys.argv) > 1 else "init"

    if command == "init":
        path = init_db()
        print(f"OK: Đã tạo cơ sở dữ liệu tại {path}")

    elif command == "summary":
        init_db()
        print(json.dumps(get_summary(), ensure_ascii=False))

    elif command == "label":
        init_db()
        label_pending()
    elif command == "list":
        init_db()
        list_aps()

    else:
        raise SystemExit("Cách dùng: python database.py [init|summary|label]")


if __name__ == "__main__":
    main()
