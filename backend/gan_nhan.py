import datetime as dt
from pathlib import Path
from typing import Any, Optional

from .co_so_du_lieu import ket_noi_csdl, khoi_tao_csdl
from .dac_trung import chuyen_ban_ghi_ap_thanh_dac_trung, danh_gia_theo_bang_luat

MUC_RUI_RO_HOP_LE = {"thap", "trung_binh", "cao"}


def _thoi_diem_hien_tai() -> str:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")


def gan_nhan_ap(
    ma_phien: str,
    bssid: str,
    muc_rui_ro: str,
    ly_do: str,
    nguoi_gan: str,
    duong_dan_csdl: Optional[Path] = None,
) -> dict[str, Any]:
    """Gán 1 nhãn mức rủi ro và lý do bắt buộc cho cặp (ma_phien, bssid)."""
    khoi_tao_csdl(duong_dan_csdl)
    muc = muc_rui_ro.strip().lower()
    if muc not in MUC_RUI_RO_HOP_LE:
        raise ValueError(f"Mức rủi ro không hợp lệ: {muc_rui_ro}. Chỉ chấp nhận: thap, trung_binh, cao.")
    ly_do_chuan = ly_do.strip()
    if not ly_do_chuan:
        raise ValueError("Lý do gán nhãn không được để trống.")
    bssid_chuan = bssid.strip().lower()
    nguoi = nguoi_gan.strip() or "mongkieu"
    ts = _thoi_diem_hien_tai()

    with ket_noi_csdl(duong_dan_csdl) as conn:
        conn.execute(
            """
            INSERT INTO nhan (ma_phien, bssid, muc_rui_ro, ly_do, nguoi_gan, thoi_diem)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(ma_phien, bssid) DO UPDATE SET
                muc_rui_ro = excluded.muc_rui_ro,
                ly_do = excluded.ly_do,
                nguoi_gan = excluded.nguoi_gan,
                thoi_diem = excluded.thoi_diem
            """,
            (ma_phien, bssid_chuan, muc, ly_do_chuan, nguoi, ts),
        )

    return {
        "ma_phien": ma_phien,
        "bssid": bssid_chuan,
        "muc_rui_ro": muc,
        "ly_do": ly_do_chuan,
        "nguoi_gan": nguoi,
        "thoi_diem": ts,
    }


def tu_dong_gan_nhan_theo_luat(
    ma_phien: str,
    nguoi_gan: str = "mongkieu",
    duong_dan_csdl: Optional[Path] = None,
) -> int:
    """Tự động gán nhãn gợi ý cho toàn bộ điểm phát trong phiên theo bảng luật."""
    khoi_tao_csdl(duong_dan_csdl)
    with ket_noi_csdl(duong_dan_csdl) as conn:
        rows = conn.execute(
            "SELECT * FROM diem_truy_cap WHERE ma_phien = ?",
            (ma_phien,),
        ).fetchall()
    dem = 0
    for row in rows:
        ap = dict(row)
        dac_trung = chuyen_ban_ghi_ap_thanh_dac_trung(ap)
        muc, ly_do = danh_gia_theo_bang_luat(dac_trung)
        gan_nhan_ap(ma_phien, ap["bssid"], muc, ly_do, nguoi_gan, duong_dan_csdl=duong_dan_csdl)
        dem += 1
    return dem


def lay_danh_sach_ap_kem_nhan(ma_phien: str, duong_dan_csdl: Optional[Path] = None) -> list[dict[str, Any]]:
    """Lấy danh sách điểm phát trong phiên kèm nhãn rủi ro (nếu đã gán)."""
    khoi_tao_csdl(duong_dan_csdl)
    with ket_noi_csdl(duong_dan_csdl) as conn:
        rows = conn.execute(
            """
            SELECT d.*, n.muc_rui_ro, n.ly_do, n.nguoi_gan, n.thoi_diem AS thoi_diem_gan
            FROM diem_truy_cap d
            LEFT JOIN nhan n ON d.ma_phien = n.ma_phien AND d.bssid = n.bssid
            WHERE d.ma_phien = ?
            ORDER BY d.ssid, d.bssid
            """,
            (ma_phien,),
        ).fetchall()
    return [dict(r) for r in rows]
