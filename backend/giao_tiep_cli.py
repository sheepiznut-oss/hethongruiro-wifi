import base64
import json
import sys
from pathlib import Path

from .bao_cao import lay_bao_cao_phien, lay_danh_sach_phien, xuat_bao_cao_csv
from .cau_hinh import DUONG_DAN_LAB_YAML, DUONG_DAN_NHAT_KY_TU_CHOI, doc_cau_hinh_lab
from .co_so_du_lieu import khoi_tao_csdl
from .dac_trung import chuyen_ban_ghi_ap_thanh_dac_trung, danh_gia_theo_bang_luat
from .du_doan_mo_hinh import du_doan_ban_ghi
from .gan_nhan import gan_nhan_ap, lay_danh_sach_ap_kem_nhan, tu_dong_gan_nhan_theo_luat
from .huan_luyen import huan_luyen_va_danh_gia, lay_lich_su_huan_luyen
from .quet_wifi import chay_quet_truc_tiep, nhap_phien_csv_airodump


def _giai_ma_du_lieu(chuoi_b64: str) -> dict:
    raw = base64.b64decode(chuoi_b64.encode("ascii")).decode("utf-8")
    return json.loads(raw)


def _ma_hoa_phan_hoi(doi_tuong: dict) -> str:
    raw = json.dumps(doi_tuong, ensure_ascii=False).encode("utf-8")
    return base64.b64encode(raw).decode("ascii")


def xu_ly_hanh_dong(hanh_dong: str, du_lieu: dict) -> dict:
    khoi_tao_csdl()

    if hanh_dong == "danh_sach_dai":
        cfg = doc_cau_hinh_lab(DUONG_DAN_LAB_YAML)
        cac_dai = []
        for ten, thong_tin in (cfg.get("ranges") or {}).items():
            cac_dai.append({
                "ten": ten,
                "mo_ta": (thong_tin or {}).get("mo_ta", ""),
                "so_bssid": len((thong_tin or {}).get("bssid") or []),
            })
        return {"ok": True, "data": cac_dai}

    if hanh_dong == "quet_truc_tiep":
        res = chay_quet_truc_tiep(
            ten_dai=du_lieu["dai_mang"],
            nguoi_chay=du_lieu.get("nguoi_chay", "mongkieu"),
        )
        return {"ok": True, "data": res}

    if hanh_dong == "nhap_csv":
        res = nhap_phien_csv_airodump(
            duong_dan_csv=Path(du_lieu["csv_path"]),
            ten_dai=du_lieu["dai_mang"],
            nguoi_chay=du_lieu.get("nguoi_chay", "mongkieu"),
            ma_phien=du_lieu.get("ma_phien") or None,
        )
        return {"ok": True, "data": res}

    if hanh_dong == "xem_nhat_ky_tu_choi":
        noi_dung = ""
        if DUONG_DAN_NHAT_KY_TU_CHOI.exists():
            noi_dung = DUONG_DAN_NHAT_KY_TU_CHOI.read_text(encoding="utf-8", errors="replace")
        return {"ok": True, "data": {"log": noi_dung, "path": str(DUONG_DAN_NHAT_KY_TU_CHOI)}}

    if hanh_dong == "danh_sach_phien":
        return {"ok": True, "data": lay_danh_sach_phien()}

    if hanh_dong == "lay_ap_phien":
        aps = lay_danh_sach_ap_kem_nhan(du_lieu["ma_phien"])
        return {"ok": True, "data": aps}

    if hanh_dong == "gan_nhan":
        res = gan_nhan_ap(
            ma_phien=du_lieu["ma_phien"],
            bssid=du_lieu["bssid"],
            muc_rui_ro=du_lieu["muc_rui_ro"],
            ly_do=du_lieu["ly_do"],
            nguoi_gan=du_lieu.get("nguoi_gan", "mongkieu"),
        )
        return {"ok": True, "data": res}

    if hanh_dong == "goi_y_nhan":
        dt = chuyen_ban_ghi_ap_thanh_dac_trung(du_lieu)
        muc, ly_do = danh_gia_theo_bang_luat(dt)
        return {"ok": True, "data": {"muc_rui_ro": muc, "ly_do": ly_do}}

    if hanh_dong == "tu_dong_gan_nhan":
        so_luong = tu_dong_gan_nhan_theo_luat(
            ma_phien=du_lieu["ma_phien"],
            nguoi_gan=du_lieu.get("nguoi_gan", "mongkieu"),
        )
        return {"ok": True, "data": {"so_ap_da_gan": so_luong}}

    if hanh_dong == "du_doan":
        res = du_doan_ban_ghi(du_lieu)
        return {"ok": True, "data": res}

    if hanh_dong == "bao_cao_phien":
        res = lay_bao_cao_phien(du_lieu["ma_phien"])
        return {"ok": True, "data": res}

    if hanh_dong == "xuat_csv":
        duong_dan = xuat_bao_cao_csv(
            ma_phien=du_lieu["ma_phien"],
            duong_dan_xuat=Path(du_lieu["output_path"]) if du_lieu.get("output_path") else None,
        )
        return {"ok": True, "data": {"path": str(duong_dan)}}

    if hanh_dong == "huan_luyen":
        res = huan_luyen_va_danh_gia(
            hat_giong=int(du_lieu.get("hat_giong", 42)),
            ty_le_tach=float(du_lieu.get("ty_le_tach", 0.2)),
        )
        return {"ok": True, "data": res}

    if hanh_dong == "lich_su_huan_luyen":
        return {"ok": True, "data": lay_lich_su_huan_luyen()}

    raise ValueError(f"Không hỗ trợ hành động: {hanh_dong}")


def chinh() -> None:
    if len(sys.argv) < 2:
        print("Cách dùng: python -m backend.giao_tiep_cli <hanh_dong> [du_lieu_base64_json]", file=sys.stderr)
        sys.exit(2)

    hanh_dong = sys.argv[1]
    du_lieu = _giai_ma_du_lieu(sys.argv[2]) if len(sys.argv) >= 3 and sys.argv[2] else {}
    dang_b64 = "--b64" in sys.argv

    try:
        phan_hoi = xu_ly_hanh_dong(hanh_dong, du_lieu)
    except Exception as exc:
        phan_hoi = {"ok": False, "error": str(exc)}

    if dang_b64:
        print(_ma_hoa_phan_hoi(phan_hoi))
    else:
        print(json.dumps(phan_hoi, ensure_ascii=False))


if __name__ == "__main__":
    chinh()
