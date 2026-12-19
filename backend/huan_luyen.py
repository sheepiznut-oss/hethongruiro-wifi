import datetime as dt
import hashlib
import json
import random
import subprocess
from pathlib import Path
from typing import Any, Optional

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from sklearn.model_selection import GroupShuffleSplit, train_test_split
from sklearn.preprocessing import LabelEncoder

from .cau_hinh import (
    DUONG_DAN_CHI_SO,
    DUONG_DAN_MA_HOA_NHAN,
    DUONG_DAN_MO_HINH,
    THU_MUC_GOC,
    dam_bao_thu_muc,
)
from .co_so_du_lieu import ket_noi_csdl, khoi_tao_csdl
from .dac_trung import (
    COT_DAC_TRUNG,
    COT_DAC_TRUNG_MO_HINH,
    bo_sung_dac_trung_mo_hinh,
    chuyen_ban_ghi_ap_thanh_dac_trung,
    danh_gia_theo_bang_luat,
)


def _thoi_diem_hien_tai() -> str:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")


def _lay_phien_ban_ma() -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(THU_MUC_GOC),
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        if out:
            return out
    except Exception:
        pass
    return "local-v1.0"


def tai_tap_du_lieu_da_gan_nhan(duong_dan_csdl: Optional[Path] = None) -> pd.DataFrame:
    """Tải toàn bộ dữ liệu điểm phát đã gán nhãn theo thứ tự cố định."""
    khoi_tao_csdl(duong_dan_csdl)
    with ket_noi_csdl(duong_dan_csdl) as conn:
        rows = conn.execute(
            """
            SELECT d.ma_phien, d.ssid, d.bssid, d.ma_hoa, d.kenh, d.cuong_do_dbm,
                   d.cipher, d.xac_thuc, d.so_beacon, d.pmf_ho_tro, d.pmf_bat_buoc,
                   d.co_wps, d.evil_twin, d.thoi_diem,
                   n.muc_rui_ro, n.ly_do, n.nguoi_gan
            FROM diem_truy_cap d
            INNER JOIN nhan n ON d.ma_phien = n.ma_phien AND d.bssid = n.bssid
            ORDER BY d.ma_phien ASC, d.bssid ASC, d.thoi_diem ASC
            """
        ).fetchall()

    ban_ghi = []
    for r in rows:
        ap = dict(r)
        dt_mo_hinh = bo_sung_dac_trung_mo_hinh(chuyen_ban_ghi_ap_thanh_dac_trung(ap))
        dt_mo_hinh["ma_phien"] = ap["ma_phien"]
        dt_mo_hinh["bssid"] = ap["bssid"]
        dt_mo_hinh["muc_rui_ro"] = ap["muc_rui_ro"]
        ban_ghi.append(dt_mo_hinh)
    return pd.DataFrame(ban_ghi)


def tinh_ma_bam_du_lieu(df: pd.DataFrame) -> str:
    cols = ["ma_phien", "bssid"] + COT_DAC_TRUNG + ["muc_rui_ro"]
    canonical = df[cols].to_csv(index=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()[:16]


def _chia_tap_co_dinh(
    df: pd.DataFrame, ty_le_tach: float, hat_giong: int
) -> tuple[np.ndarray, np.ndarray, str]:
    """Tách tập huấn luyện/kiểm thử theo nhóm BSSID để tránh rò rỉ dữ liệu."""
    groups = df["bssid"].values
    y = df["muc_rui_ro"].values
    unique_groups = np.unique(groups)

    if len(unique_groups) >= 5:
        for lan_thu in range(20):
            gss = GroupShuffleSplit(n_splits=1, test_size=ty_le_tach, random_state=hat_giong + lan_thu)
            train_idx, test_idx = next(gss.split(df, y, groups=groups))
            if set(y[train_idx]) == set(y) and len(test_idx) > 0:
                return train_idx, test_idx, "GroupShuffleSplit(bssid)"

    indices = np.arange(len(df))
    try:
        train_idx, test_idx = train_test_split(
            indices, test_size=ty_le_tach, stratify=y, random_state=hat_giong
        )
        return train_idx, test_idx, "StratifiedShuffleSplit"
    except ValueError:
        train_idx, test_idx = train_test_split(
            indices, test_size=ty_le_tach, random_state=hat_giong
        )
        return train_idx, test_idx, "RandomShuffleSplit"


def huan_luyen_va_danh_gia(
    hat_giong: int = 42,
    ty_le_tach: float = 0.2,
    duong_dan_csdl: Optional[Path] = None,
    duong_dan_mo_hinh: Path = DUONG_DAN_MO_HINH,
    duong_dan_ma_hoa: Path = DUONG_DAN_MA_HOA_NHAN,
    duong_dan_chi_so: Path = DUONG_DAN_CHI_SO,
    luu_vao_csdl: bool = True,
) -> dict[str, Any]:
    """Tách dữ liệu lặp lại được, huấn luyện mô hình AI so sánh với bảng luật và lưu kết quả."""
    dam_bao_thu_muc()
    random.seed(hat_giong)
    np.random.seed(hat_giong)

    df = tai_tap_du_lieu_da_gan_nhan(duong_dan_csdl)
    if len(df) < 6:
        raise ValueError(f"Cần ít nhất 6 mẫu đã gán nhãn để huấn luyện (hiện có {len(df)}).")

    ma_bam = tinh_ma_bam_du_lieu(df)
    phien_ban = _lay_phien_ban_ma()

    train_idx, test_idx, phuong_phap = _chia_tap_co_dinh(df, ty_le_tach=ty_le_tach, hat_giong=hat_giong)

    X_train = df.iloc[train_idx][COT_DAC_TRUNG_MO_HINH].reset_index(drop=True)
    y_train_str = df.iloc[train_idx]["muc_rui_ro"].values
    X_test = df.iloc[test_idx][COT_DAC_TRUNG_MO_HINH].reset_index(drop=True)
    y_test_str = df.iloc[test_idx]["muc_rui_ro"].values

    bo_ma_hoa = LabelEncoder()
    bo_ma_hoa.fit(["cao", "thap", "trung_binh"])
    y_train = bo_ma_hoa.transform(y_train_str)

    mo_hinh = ExtraTreesClassifier(
        n_estimators=100,
        max_depth=8,
        class_weight="balanced",
        random_state=hat_giong,
    )
    mo_hinh.fit(X_train, y_train)

    y_pred = mo_hinh.predict(X_test)
    y_pred_str = bo_ma_hoa.inverse_transform(y_pred)

    du_doan_luat = [
        danh_gia_theo_bang_luat(X_test.iloc[i].to_dict())[0]
        for i in range(len(X_test))
    ]

    thu_tu_nhan = ["thap", "trung_binh", "cao"]
    acc = round(float(accuracy_score(y_test_str, y_pred_str)), 4)
    f1 = round(float(f1_score(y_test_str, y_pred_str, average="macro", zero_division=0)), 4)
    base_acc = round(float(accuracy_score(y_test_str, du_doan_luat)), 4)
    base_f1 = round(float(f1_score(y_test_str, du_doan_luat, average="macro", zero_division=0)), 4)
    cm = confusion_matrix(y_test_str, y_pred_str, labels=thu_tu_nhan).tolist()

    chi_so = {
        "hat_giong": int(hat_giong),
        "ty_le_tach": float(ty_le_tach),
        "phuong_phap_tach": phuong_phap,
        "tong_mau": int(len(df)),
        "so_mau_train": int(len(X_train)),
        "so_mau_test": int(len(X_test)),
        "accuracy": acc,
        "f1_macro": f1,
        "baseline_accuracy": base_acc,
        "baseline_f1_macro": base_f1,
        "labels_order": thu_tu_nhan,
        "confusion_matrix": cm,
        "phien_ban_ma": phien_ban,
        "hash_du_lieu": ma_bam,
        "mo_hinh": "ExtraTreesClassifier(n_estimators=100, max_depth=8, class_weight='balanced')",
    }

    duong_dan_mo_hinh.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(mo_hinh, duong_dan_mo_hinh)
    joblib.dump(bo_ma_hoa, duong_dan_ma_hoa)
    with open(duong_dan_chi_so, "w", encoding="utf-8") as f:
        json.dump(chi_so, f, indent=2, ensure_ascii=False, sort_keys=True)

    if luu_vao_csdl:
        with ket_noi_csdl(duong_dan_csdl) as conn:
            conn.execute(
                """
                INSERT INTO lan_huan_luyen (
                    thoi_diem, hat_giong, ty_le_tach, so_mau_train, so_mau_test,
                    accuracy, f1_macro, baseline_accuracy, baseline_f1_macro,
                    phien_ban_ma, hash_du_lieu, metrics_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    _thoi_diem_hien_tai(),
                    int(hat_giong),
                    float(ty_le_tach),
                    int(len(X_train)),
                    int(len(X_test)),
                    acc,
                    f1,
                    base_acc,
                    base_f1,
                    phien_ban,
                    ma_bam,
                    json.dumps(chi_so, ensure_ascii=False, sort_keys=True),
                ),
            )

    return chi_so


def lay_lich_su_huan_luyen(duong_dan_csdl: Optional[Path] = None) -> list[dict[str, Any]]:
    khoi_tao_csdl(duong_dan_csdl)
    with ket_noi_csdl(duong_dan_csdl) as conn:
        rows = conn.execute(
            "SELECT * FROM lan_huan_luyen ORDER BY id DESC LIMIT 20"
        ).fetchall()
    return [dict(r) for r in rows]
