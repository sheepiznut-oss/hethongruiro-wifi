from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd

from .cau_hinh import DUONG_DAN_MA_HOA_NHAN, DUONG_DAN_MO_HINH
from .dac_trung import COT_DAC_TRUNG_MO_HINH, bo_sung_dac_trung_mo_hinh, tao_giai_thich_dac_trung


def _tinh_dong_gop_mot_cay(cay, x_row: np.ndarray, chi_so_lop: int) -> np.ndarray:
    """Tính mức đóng góp xác suất của từng đặc trưng dọc theo đường đi trên 1 cây quyết định."""
    so_dac_trung = x_row.shape[0]
    dong_gop = np.zeros(so_dac_trung, dtype=float)
    tree_ = cay.tree_

    node_id = 0
    while tree_.children_left[node_id] != tree_.children_right[node_id]:
        feat_idx = tree_.feature[node_id]
        thresh = tree_.threshold[node_id]
        next_node = tree_.children_left[node_id] if x_row[feat_idx] <= thresh else tree_.children_right[node_id]

        parent_vals = tree_.value[node_id][0]
        child_vals = tree_.value[next_node][0]
        parent_prob = parent_vals[chi_so_lop] / parent_vals.sum() if parent_vals.sum() > 0 else 0.0
        child_prob = child_vals[chi_so_lop] / child_vals.sum() if child_vals.sum() > 0 else 0.0

        dong_gop[feat_idx] += (child_prob - parent_prob)
        node_id = next_node
    return dong_gop


def giai_thich_du_doan(mo_hinh: Any, x_df: pd.DataFrame, chi_so_lop: int, so_yeu_to: int = 3) -> list[dict[str, Any]]:
    """Trả về tối đa 3 yếu tố đóng góp cao nhất từ mô hình đã huấn luyện."""
    x_row = x_df.iloc[0].to_numpy(dtype=float)

    if hasattr(mo_hinh, "estimators_"):
        tong_dong_gop = np.mean(
            [_tinh_dong_gop_mot_cay(est, x_row, chi_so_lop) for est in mo_hinh.estimators_],
            axis=0,
        )
    elif hasattr(mo_hinh, "tree_"):
        tong_dong_gop = _tinh_dong_gop_mot_cay(mo_hinh, x_row, chi_so_lop)
    elif hasattr(mo_hinh, "coef_"):
        coef = mo_hinh.coef_[chi_so_lop] if mo_hinh.coef_.ndim > 1 else mo_hinh.coef_[0]
        tong_dong_gop = coef * x_row
    else:
        tong_dong_gop = np.zeros(len(COT_DAC_TRUNG_MO_HINH), dtype=float)

    thu_tu = sorted(
        range(len(COT_DAC_TRUNG_MO_HINH)),
        key=lambda idx: (tong_dong_gop[idx], abs(tong_dong_gop[idx])),
        reverse=True,
    )

    yeu_to: list[dict[str, Any]] = []
    for idx in thu_tu:
        if len(yeu_to) >= so_yeu_to:
            break
        diem = float(tong_dong_gop[idx])
        if abs(diem) < 1e-6 and len(yeu_to) > 0:
            continue
        ten_dt = COT_DAC_TRUNG_MO_HINH[idx]
        gia_tri = x_df.iloc[0][ten_dt]
        yeu_to.append({
            "dac_trung": ten_dt,
            "gia_tri": float(gia_tri) if ten_dt == "cuong_do_dbm" else int(round(float(gia_tri))),
            "dong_gop": round(diem, 4),
            "mo_ta": tao_giai_thich_dac_trung(ten_dt, gia_tri),
        })

    return yeu_to[:so_yeu_to]


def du_doan_ban_ghi(
    dac_trung: dict[str, Any],
    duong_dan_mo_hinh: Path = DUONG_DAN_MO_HINH,
    duong_dan_ma_hoa: Path = DUONG_DAN_MA_HOA_NHAN,
) -> dict[str, Any]:
    """Dự đoán mức rủi ro Wi-Fi và trả về tối đa 3 yếu tố giải thích quan trọng nhất."""
    if not Path(duong_dan_mo_hinh).exists() or not Path(duong_dan_ma_hoa).exists():
        raise FileNotFoundError("Chưa có mô hình đã huấn luyện. Vui lòng chạy huấn luyện trước.")

    mo_hinh = joblib.load(duong_dan_mo_hinh)
    bo_ma_hoa = joblib.load(duong_dan_ma_hoa)

    dong = bo_sung_dac_trung_mo_hinh(dac_trung)
    x_df = pd.DataFrame([dong], columns=COT_DAC_TRUNG_MO_HINH)

    chi_so_du_doan = int(mo_hinh.predict(x_df)[0])
    nhan_du_doan = str(bo_ma_hoa.inverse_transform([chi_so_du_doan])[0])

    ban_do_xac_suat: dict[str, float] = {}
    if hasattr(mo_hinh, "predict_proba"):
        probs = mo_hinh.predict_proba(x_df)[0]
        for cls_i, p in enumerate(probs):
            ten_lop = str(bo_ma_hoa.inverse_transform([cls_i])[0])
            ban_do_xac_suat[ten_lop] = round(float(p), 4)

    yeu_to = giai_thich_du_doan(mo_hinh, x_df, chi_so_du_doan, so_yeu_to=3)

    return {
        "muc_rui_ro": nhan_du_doan,
        "xac_suat": ban_do_xac_suat,
        "yeu_to_giai_thich": yeu_to,
    }
