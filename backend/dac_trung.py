from typing import Any

COT_DAC_TRUNG = [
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
]

COT_DAC_TRUNG_MO_HINH = COT_DAC_TRUNG + ["kenh_chong_lan"]

KENH_24GHZ_KHONG_CHONG_LAN = {1, 6, 11}


def la_kenh_chong_lan(kenh: Any) -> int:
    try:
        ch = int(round(float(kenh)))
    except (TypeError, ValueError):
        return 0
    return 1 if (1 <= ch <= 14 and ch not in KENH_24GHZ_KHONG_CHONG_LAN) else 0


def bo_sung_dac_trung_mo_hinh(dac_trung: dict[str, Any]) -> dict[str, Any]:
    """Bổ sung đặc trưng suy diễn kenh_chong_lan từ 14 đặc trưng đầu vào."""
    out = {col: dac_trung.get(col, 0) for col in COT_DAC_TRUNG}
    out["kenh_chong_lan"] = la_kenh_chong_lan(out["kenh"])
    return out


def chuyen_ban_ghi_ap_thanh_dac_trung(ap: dict[str, Any]) -> dict[str, Any]:
    """Chuyển bản ghi điểm phát Wi-Fi thành 14 đặc trưng đầu vào cho mô hình."""
    ma_hoa = str(ap.get("ma_hoa") or "").upper()
    cipher = str(ap.get("cipher") or "").upper()
    xac_thuc = str(ap.get("xac_thuc") or "").upper()

    wep = 1 if "WEP" in ma_hoa else 0
    wpa1 = 1 if ("WPA1" in ma_hoa or (ma_hoa.strip() == "WPA")) else 0
    wpa2 = 1 if "WPA2" in ma_hoa else 0
    wpa3 = 1 if ("WPA3" in ma_hoa or "SAE" in xac_thuc) else 0
    mang_mo = 1 if (ma_hoa.strip() in ("", "--", "OPN", "OPEN") and not (wep or wpa1 or wpa2 or wpa3)) else 0

    tkip = 1 if "TKIP" in cipher else 0
    ccmp = 1 if ("CCMP" in cipher or "AES" in cipher or (wpa2 and not tkip)) else 0

    kenh = int(ap.get("kenh") or 0)
    pwr_raw = ap.get("cuong_do_dbm")
    cuong_do_dbm = float(pwr_raw) if pwr_raw not in (None, "", "-1") else -70.0
    so_beacon = int(ap.get("so_beacon") or 0)

    return {
        "kenh": kenh,
        "cuong_do_dbm": cuong_do_dbm,
        "so_beacon": so_beacon,
        "pmf_ho_tro": int(ap.get("pmf_ho_tro") or 0),
        "pmf_bat_buoc": int(ap.get("pmf_bat_buoc") or 0),
        "co_wps": int(ap.get("co_wps") or 0),
        "mang_mo": mang_mo,
        "wep": wep,
        "wpa1": wpa1,
        "wpa2": wpa2,
        "wpa3": wpa3,
        "tkip": tkip,
        "ccmp": ccmp,
        "evil_twin": int(ap.get("evil_twin") or 0),
    }


def danh_gia_theo_bang_luat(dac_trung: dict[str, Any]) -> tuple[str, str]:
    """Đánh giá mức rủi ro theo bảng luật chuyên gia."""
    if int(dac_trung.get("evil_twin", 0)) == 1:
        return "cao", "Có dấu hiệu điểm phát giả mạo (Evil Twin)"
    if int(dac_trung.get("mang_mo", 0)) == 1:
        return "cao", "Mạng mở không có mã hóa"
    if int(dac_trung.get("wep", 0)) == 1:
        return "cao", "Sử dụng giao thức mã hóa yếu WEP"

    ly_do_tb = []
    if int(dac_trung.get("wpa1", 0)) == 1:
        ly_do_tb.append("Còn sử dụng WPA1 cũ")
    if int(dac_trung.get("tkip", 0)) == 1:
        ly_do_tb.append("Sử dụng mã hóa luồng TKIP yếu")
    kenh = int(dac_trung.get("kenh", 0))
    if 1 <= kenh <= 14 and kenh not in KENH_24GHZ_KHONG_CHONG_LAN:
        ly_do_tb.append(f"Kênh 2.4 GHz chồng lấn (kênh {kenh})")
    if int(dac_trung.get("co_wps", 0)) == 1:
        ly_do_tb.append("Đang bật WPS")
    if ly_do_tb:
        return "trung_binh", "; ".join(ly_do_tb)

    return "thap", "WPA2-AES/WPA3 trên kênh không chồng lấn"


def tao_giai_thich_dac_trung(ten_dac_trung: str, gia_tri: Any) -> str:
    """Chuyển tên đặc trưng kỹ thuật và giá trị thành giải thích tiếng Việt ngắn gọn."""
    v = float(gia_tri) if gia_tri is not None else 0.0
    if ten_dac_trung == "mang_mo":
        return "Mạng mở không mã hóa" if v >= 0.5 else "Mạng có bật mã hóa"
    if ten_dac_trung == "wep":
        return "Sử dụng mã hóa yếu WEP" if v >= 0.5 else "Không sử dụng WEP"
    if ten_dac_trung == "evil_twin":
        return "Có dấu hiệu giả mạo AP (Evil Twin)" if v >= 0.5 else "Không có dấu hiệu Evil Twin"
    if ten_dac_trung == "wpa1":
        return "Còn hỗ trợ WPA1 cũ" if v >= 0.5 else "Không sử dụng WPA1"
    if ten_dac_trung == "tkip":
        return "Sử dụng cipher TKIP yếu" if v >= 0.5 else "Không sử dụng TKIP"
    if ten_dac_trung == "co_wps":
        return "Đang bật WPS" if v >= 0.5 else "Không quảng bá WPS"
    if ten_dac_trung == "wpa2":
        return "Sử dụng mã hóa WPA2" if v >= 0.5 else "Không sử dụng WPA2"
    if ten_dac_trung == "wpa3":
        return "Hỗ trợ chuẩn bảo mật WPA3" if v >= 0.5 else "Chưa bật WPA3"
    if ten_dac_trung == "ccmp":
        return "Sử dụng cipher an toàn CCMP/AES" if v >= 0.5 else "Không sử dụng CCMP/AES"
    if ten_dac_trung == "pmf_ho_tro":
        return "Hỗ trợ bảo vệ khung quản lý (PMF)" if v >= 0.5 else "Chưa hỗ trợ PMF (dễ bị ngắt kết nối)"
    if ten_dac_trung == "pmf_bat_buoc":
        return "Bắt buộc PMF" if v >= 0.5 else "Không bắt buộc PMF"
    if ten_dac_trung == "kenh_chong_lan":
        return "Kênh 2.4 GHz chồng lấn (không thuộc 1, 6, 11)" if v >= 0.5 else "Kênh phát không chồng lấn"
    if ten_dac_trung == "kenh":
        ch = int(round(v))
        if 1 <= ch <= 14 and ch not in KENH_24GHZ_KHONG_CHONG_LAN:
            return f"Kênh 2.4 GHz chồng lấn (kênh {ch})"
        return f"Kênh phát ổn định (kênh {ch})"
    if ten_dac_trung == "cuong_do_dbm":
        return f"Cường độ tín hiệu ({v:.0f} dBm)"
    if ten_dac_trung == "so_beacon":
        return f"Số khung beacon thu được ({int(round(v))})"
    return f"{ten_dac_trung}={gia_tri}"
