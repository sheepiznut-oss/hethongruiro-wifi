from contextlib import contextmanager
import sqlite3
from pathlib import Path
from typing import Iterator, Optional

from .cau_hinh import DUONG_DAN_CSDL, dam_bao_thu_muc

CAU_TRUC_SQL = """
PRAGMA foreign_keys = ON;

-- Bảng phiên quét Wi-Fi
CREATE TABLE IF NOT EXISTS phien_quet (
    ma_phien TEXT PRIMARY KEY,
    dai_mang TEXT NOT NULL,
    thoi_diem TEXT NOT NULL,
    nguoi_chay TEXT NOT NULL,
    nguon_du_lieu TEXT NOT NULL DEFAULT 'scan'
);

-- Bảng điểm truy cập (AP) thu thập được
CREATE TABLE IF NOT EXISTS diem_truy_cap (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ma_phien TEXT NOT NULL,
    ssid TEXT NOT NULL,
    bssid TEXT NOT NULL,
    ma_hoa TEXT NOT NULL,
    kenh INTEGER NOT NULL,
    cuong_do_dbm REAL,
    cipher TEXT NOT NULL DEFAULT '',
    xac_thuc TEXT NOT NULL DEFAULT '',
    so_beacon INTEGER NOT NULL DEFAULT 0,
    pmf_ho_tro INTEGER NOT NULL DEFAULT 0,
    pmf_bat_buoc INTEGER NOT NULL DEFAULT 0,
    co_wps INTEGER NOT NULL DEFAULT 0,
    evil_twin INTEGER NOT NULL DEFAULT 0,
    thoi_diem TEXT NOT NULL,
    UNIQUE(ma_phien, bssid, thoi_diem),
    FOREIGN KEY (ma_phien) REFERENCES phien_quet(ma_phien) ON DELETE CASCADE
);

-- Bảng nhãn rủi ro (mỗi điểm truy cập trong 1 phiên tối đa 1 nhãn)
CREATE TABLE IF NOT EXISTS nhan (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ma_phien TEXT NOT NULL,
    bssid TEXT NOT NULL,
    muc_rui_ro TEXT NOT NULL CHECK (muc_rui_ro IN ('thap', 'trung_binh', 'cao')),
    ly_do TEXT NOT NULL CHECK (length(trim(ly_do)) > 0),
    nguoi_gan TEXT NOT NULL,
    thoi_diem TEXT NOT NULL,
    UNIQUE(ma_phien, bssid),
    FOREIGN KEY (ma_phien) REFERENCES phien_quet(ma_phien) ON DELETE CASCADE
);

-- Bảng lịch sử các lần huấn luyện mô hình
CREATE TABLE IF NOT EXISTS lan_huan_luyen (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    thoi_diem TEXT NOT NULL,
    hat_giong INTEGER NOT NULL,
    ty_le_tach REAL NOT NULL,
    so_mau_train INTEGER NOT NULL,
    so_mau_test INTEGER NOT NULL,
    accuracy REAL NOT NULL,
    f1_macro REAL NOT NULL,
    baseline_accuracy REAL NOT NULL,
    baseline_f1_macro REAL NOT NULL,
    phien_ban_ma TEXT NOT NULL,
    hash_du_lieu TEXT NOT NULL,
    metrics_json TEXT NOT NULL
);
"""


@contextmanager
def ket_noi_csdl(duong_dan_csdl: Optional[Path] = None) -> Iterator[sqlite3.Connection]:
    dam_bao_thu_muc()
    path = Path(duong_dan_csdl) if duong_dan_csdl else DUONG_DAN_CSDL
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def khoi_tao_csdl(duong_dan_csdl: Optional[Path] = None) -> Path:
    path = Path(duong_dan_csdl) if duong_dan_csdl else DUONG_DAN_CSDL
    with ket_noi_csdl(path) as conn:
        conn.executescript(CAU_TRUC_SQL)
    return path
