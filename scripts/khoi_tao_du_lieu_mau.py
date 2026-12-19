"""
Khởi tạo cơ sở dữ liệu SQLite mẫu gồm:
1. Các phiên quét thực tế STU_* (được lọc theo lab.yaml).
2. Một phiên mẫu phòng lab (lab-mau) chứa đủ 3 mức rủi ro (thap, trung_binh, cao).
3. Gán nhãn theo bảng luật và huấn luyện mô hình ban đầu.
"""
from pathlib import Path
import sys

THU_MUC_GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(THU_MUC_GOC))

from backend.cau_hinh import DUONG_DAN_CSDL
from backend.co_so_du_lieu import khoi_tao_csdl
from backend.gan_nhan import gan_nhan_ap, tu_dong_gan_nhan_theo_luat
from backend.huan_luyen import huan_luyen_va_danh_gia
from backend.quet_wifi import luu_phien_da_loc, nhap_phien_csv_airodump


def tao_du_lieu_mau() -> None:
    if DUONG_DAN_CSDL.exists():
        DUONG_DAN_CSDL.unlink()
    khoi_tao_csdl()
    thu_muc_n01 = THU_MUC_GOC.parent / "n01"

    cac_phien_thuc_te = [
        ("S20261210T061614", "S20261210T061614-01.csv"),
        ("S20261217T032339", "S20261217T032339-01.csv"),
        ("S20261217T054051", "S20261217T054051-01.csv"),
        ("S20261217T054819", "S20261217T054819-01.csv"),
    ]
    for ma_phien, ten_tep in cac_phien_thuc_te:
        tep_csv = thu_muc_n01 / ten_tep
        if tep_csv.exists():
            res = nhap_phien_csv_airodump(
                duong_dan_csv=tep_csv,
                ten_dai="lab-a",
                nguoi_chay="mongkieu",
                ma_phien=ma_phien,
            )
            so_da_gan = tu_dong_gan_nhan_theo_luat(ma_phien, nguoi_gan="mongkieu")
            print(f"[lab-a] Đã nạp {ma_phien}: {res['so_ap_lab']}/{res['tong_ap_nghe_duoc']} AP, đã gán nhãn={so_da_gan}")

    ap_mau = [
        {
            "ssid": "LAB-SECURE",
            "bssid": "02:4c:41:42:00:01",
            "ma_hoa": "WPA2 WPA3",
            "kenh": 1,
            "cuong_do_dbm": -49.0,
            "cipher": "CCMP",
            "xac_thuc": "SAE PSK",
            "so_beacon": 120,
            "pmf_ho_tro": 1,
            "pmf_bat_buoc": 0,
            "co_wps": 0,
            "evil_twin": 0,
            "thoi_diem": "2026-12-17T09:05:00+07:00",
        },
        {
            "ssid": "LAB-SECURE-5G",
            "bssid": "02:4c:41:42:00:07",
            "ma_hoa": "WPA3",
            "kenh": 6,
            "cuong_do_dbm": -45.0,
            "cipher": "CCMP",
            "xac_thuc": "SAE",
            "so_beacon": 130,
            "pmf_ho_tro": 1,
            "pmf_bat_buoc": 1,
            "co_wps": 0,
            "evil_twin": 0,
            "thoi_diem": "2026-12-17T09:05:00+07:00",
        },
        {
            "ssid": "LAB-WPA2-OK",
            "bssid": "02:4c:41:42:00:03",
            "ma_hoa": "WPA2",
            "kenh": 11,
            "cuong_do_dbm": -52.0,
            "cipher": "CCMP",
            "xac_thuc": "PSK",
            "so_beacon": 115,
            "pmf_ho_tro": 0,
            "pmf_bat_buoc": 0,
            "co_wps": 0,
            "evil_twin": 0,
            "thoi_diem": "2026-12-17T09:05:00+07:00",
        },
        {
            "ssid": "LAB-LEGACY",
            "bssid": "02:4c:41:42:00:04",
            "ma_hoa": "WPA1 WPA2",
            "kenh": 3,
            "cuong_do_dbm": -65.0,
            "cipher": "CCMP TKIP",
            "xac_thuc": "PSK",
            "so_beacon": 97,
            "pmf_ho_tro": 0,
            "pmf_bat_buoc": 0,
            "co_wps": 1,
            "evil_twin": 0,
            "thoi_diem": "2026-12-17T09:05:00+07:00",
        },
        {
            "ssid": "LAB-WPS-MID",
            "bssid": "02:4c:41:42:00:02",
            "ma_hoa": "WPA2",
            "kenh": 4,
            "cuong_do_dbm": -58.0,
            "cipher": "CCMP",
            "xac_thuc": "PSK",
            "so_beacon": 102,
            "pmf_ho_tro": 0,
            "pmf_bat_buoc": 0,
            "co_wps": 1,
            "evil_twin": 0,
            "thoi_diem": "2026-12-17T09:05:00+07:00",
        },
        {
            "ssid": "LAB-GUEST",
            "bssid": "02:4c:41:42:00:05",
            "ma_hoa": "--",
            "kenh": 6,
            "cuong_do_dbm": -44.0,
            "cipher": "",
            "xac_thuc": "",
            "so_beacon": 121,
            "pmf_ho_tro": 0,
            "pmf_bat_buoc": 0,
            "co_wps": 0,
            "evil_twin": 0,
            "thoi_diem": "2026-12-17T09:05:00+07:00",
        },
        {
            "ssid": "LAB-WEP-OLD",
            "bssid": "02:4c:41:42:00:08",
            "ma_hoa": "WEP",
            "kenh": 11,
            "cuong_do_dbm": -60.0,
            "cipher": "WEP",
            "xac_thuc": "",
            "so_beacon": 88,
            "pmf_ho_tro": 0,
            "pmf_bat_buoc": 0,
            "co_wps": 0,
            "evil_twin": 0,
            "thoi_diem": "2026-12-17T09:05:00+07:00",
        },
        {
            "ssid": "LAB-SECURE",
            "bssid": "02:4c:41:42:00:66",
            "ma_hoa": "WPA2",
            "kenh": 6,
            "cuong_do_dbm": -40.0,
            "cipher": "CCMP",
            "xac_thuc": "PSK",
            "so_beacon": 140,
            "pmf_ho_tro": 0,
            "pmf_bat_buoc": 0,
            "co_wps": 1,
            "evil_twin": 1,
            "thoi_diem": "2026-12-17T09:05:00+07:00",
        },
    ]
    res_mau = luu_phien_da_loc(
        ten_dai="lab-mau",
        nguoi_chay="mongkieu",
        ap_tho=ap_mau,
        ma_phien="S20261217T090500_MAU",
        nguon_du_lieu="lab_mau_3_muc_nhan",
    )
    tu_dong_gan_nhan_theo_luat("S20261217T090500_MAU", nguoi_gan="mongkieu")
    gan_nhan_ap(
        "S20261217T090500_MAU",
        "02:4c:41:42:00:66",
        "cao",
        "SSID trùng LAB-SECURE nhưng BSSID lạ (giả lập Evil Twin)",
        "mongkieu",
    )
    print(f"[lab-mau] Đã tạo phiên mẫu S20261217T090500_MAU: {res_mau['so_ap_lab']} AP (đủ 3 mức nhãn)")

    chi_so = huan_luyen_va_danh_gia(hat_giong=42, ty_le_tach=0.2)
    print("Chỉ số mô hình đã huấn luyện:", chi_so)


if __name__ == "__main__":
    tao_du_lieu_mau()
