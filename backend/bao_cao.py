import csv
from pathlib import Path
from typing import Any, Optional

from .cau_hinh import DUONG_DAN_MA_HOA_NHAN, DUONG_DAN_MO_HINH, THU_MUC_XUAT, dam_bao_thu_muc
from .co_so_du_lieu import ket_noi_csdl, khoi_tao_csdl
from .dac_trung import chuyen_ban_ghi_ap_thanh_dac_trung
from .du_doan_mo_hinh import du_doan_ban_ghi


def lay_danh_sach_phien(duong_dan_csdl: Optional[Path] = None) -> list[dict[str, Any]]:
    """Liệt kê tất cả các phiên quét đã lưu kèm số lượng AP và số AP đã gán nhãn."""
    khoi_tao_csdl(duong_dan_csdl)
    with ket_noi_csdl(duong_dan_csdl) as conn:
        rows = conn.execute(
            """
            SELECT p.ma_phien, p.dai_mang, p.thoi_diem, p.nguoi_chay, p.nguon_du_lieu,
                   COUNT(DISTINCT d.bssid) AS so_ap,
                   COUNT(DISTINCT n.bssid) AS so_da_gan_nhan
            FROM phien_quet p
            LEFT JOIN diem_truy_cap d ON p.ma_phien = d.ma_phien
            LEFT JOIN nhan n ON p.ma_phien = n.ma_phien
            GROUP BY p.ma_phien
            ORDER BY p.thoi_diem DESC
            """
        ).fetchall()
    return [dict(r) for r in rows]


def lay_bao_cao_phien(
    ma_phien: str,
    duong_dan_csdl: Optional[Path] = None,
    duong_dan_mo_hinh: Path = DUONG_DAN_MO_HINH,
    duong_dan_ma_hoa: Path = DUONG_DAN_MA_HOA_NHAN,
) -> dict[str, Any]:
    """Mở lại báo cáo một phiên quét gồm AP, nhãn người gán, dự đoán AI và giải thích."""
    khoi_tao_csdl(duong_dan_csdl)
    with ket_noi_csdl(duong_dan_csdl) as conn:
        phien = conn.execute(
            "SELECT * FROM phien_quet WHERE ma_phien = ?",
            (ma_phien,),
        ).fetchone()
        if not phien:
            raise ValueError(f"Không tìm thấy phiên quét: {ma_phien}")

        rows = conn.execute(
            """
            SELECT d.*, n.muc_rui_ro AS nhan_nguoi_gan, n.ly_do AS ly_do_gan_nhan,
                   n.nguoi_gan, n.thoi_diem AS thoi_diem_gan_nhan
            FROM diem_truy_cap d
            LEFT JOIN nhan n ON d.ma_phien = n.ma_phien AND d.bssid = n.bssid
            WHERE d.ma_phien = ?
            ORDER BY d.ssid, d.bssid
            """,
            (ma_phien,),
        ).fetchall()

    co_mo_hinh = Path(duong_dan_mo_hinh).exists() and Path(duong_dan_ma_hoa).exists()
    danh_sach: list[dict[str, Any]] = []
    for r in rows:
        ap = dict(r)
        dac_trung = chuyen_ban_ghi_ap_thanh_dac_trung(ap)
        if co_mo_hinh:
            ket_qua = du_doan_ban_ghi(
                dac_trung,
                duong_dan_mo_hinh=duong_dan_mo_hinh,
                duong_dan_ma_hoa=duong_dan_ma_hoa,
            )
            ap["du_doan"] = ket_qua["muc_rui_ro"]
            ap["xac_suat"] = ket_qua["xac_suat"]
            ap["yeu_to_giai_thich"] = ket_qua["yeu_to_giai_thich"]
            ap["giai_thich_ngan"] = " | ".join(f["mo_ta"] for f in ket_qua["yeu_to_giai_thich"])
        else:
            ap["du_doan"] = ""
            ap["xac_suat"] = {}
            ap["yeu_to_giai_thich"] = []
            ap["giai_thich_ngan"] = "Chưa có mô hình"
        danh_sach.append(ap)

    return {
        "phien": dict(phien),
        "danh_sach_ap": danh_sach,
    }


def xuat_bao_cao_csv(
    ma_phien: str,
    duong_dan_xuat: Optional[Path] = None,
    duong_dan_csdl: Optional[Path] = None,
    duong_dan_mo_hinh: Path = DUONG_DAN_MO_HINH,
    duong_dan_ma_hoa: Path = DUONG_DAN_MA_HOA_NHAN,
) -> Path:
    """Xuất báo cáo phiên quét ra tệp CSV (đầy đủ đặc trưng, nhãn, dự đoán và giải thích)."""
    dam_bao_thu_muc()
    bao_cao = lay_bao_cao_phien(
        ma_phien,
        duong_dan_csdl=duong_dan_csdl,
        duong_dan_mo_hinh=duong_dan_mo_hinh,
        duong_dan_ma_hoa=duong_dan_ma_hoa,
    )
    out = Path(duong_dan_xuat) if duong_dan_xuat else (THU_MUC_XUAT / f"bao_cao_{ma_phien}.csv")
    out.parent.mkdir(parents=True, exist_ok=True)

    cac_cot = [
        "ma_phien",
        "thoi_diem",
        "ssid",
        "bssid",
        "ma_hoa",
        "kenh",
        "cuong_do_dbm",
        "cipher",
        "xac_thuc",
        "so_beacon",
        "nhan_nguoi_gan",
        "ly_do_gan_nhan",
        "nguoi_gan",
        "du_doan",
        "giai_thich_ngan",
    ]
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=cac_cot)
        writer.writeheader()
        for item in bao_cao["danh_sach_ap"]:
            writer.writerow({k: item.get(k, "") for k in cac_cot})
    return out
