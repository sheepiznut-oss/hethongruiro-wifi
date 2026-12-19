"""
Bộ kiểm thử tự động cho hệ thống dự đoán rủi ro Wi-Fi.
Chạy lệnh: python -m unittest tests/kiem_thu_he_thong.py -v
"""
import tempfile
import unittest
from pathlib import Path
import sys

THU_MUC_GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(THU_MUC_GOC))

from backend.bao_cao import lay_bao_cao_phien, xuat_bao_cao_csv
from backend.cau_hinh import DUONG_DAN_LAB_YAML
from backend.co_so_du_lieu import ket_noi_csdl, khoi_tao_csdl
from backend.du_doan_mo_hinh import du_doan_ban_ghi
from backend.gan_nhan import gan_nhan_ap
from backend.huan_luyen import huan_luyen_va_danh_gia
from backend.quet_wifi import (
    kiem_tra_dai_lab,
    luu_phien_da_loc,
    phan_tich_ket_qua_netsh,
    phan_tich_ket_qua_nmcli,
)


MAU_NMCLI = """\
STU_2:58\\:C1\\:7A\\:DE\\:F0\\:D1:WPA2:1:82
STU_7:58\\:D9\\:D5\\:00\\:D3\\:74:WPA2:3:76
NEIGHBOR_AP:AA\\:BB\\:CC\\:DD\\:EE\\:FF:WPA2:6:90
"""

MAU_NETSH = """\
SSID 1 : STU_2
    Network type            : Infrastructure
    Authentication          : WPA2-Personal
    Encryption              : CCMP
    BSSID 1                 : 58:c1:7a:de:f0:d1
         Signal             : 80%
         Channel            : 1
"""


class KiemThuHeThongWifi(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self.tmp.name)
        self.db_path = self.tmp_dir / "kiem_thu.db"
        self.log_path = self.tmp_dir / "tu_choi.log"
        khoi_tao_csdl(self.db_path)

    def tearDown(self):
        self.tmp.cleanup()

    def test_quet_va_loc_bssid_ngoai_lab(self):
        """Phân tích đầu ra quét thụ động và chỉ lưu các BSSID thuộc phòng lab."""
        aps_nmcli = phan_tich_ket_qua_nmcli(MAU_NMCLI)
        self.assertEqual(len(aps_nmcli), 3)
        self.assertEqual(aps_nmcli[0]["bssid"], "58:c1:7a:de:f0:d1")
        self.assertEqual(aps_nmcli[0]["kenh"], 1)

        aps_netsh = phan_tich_ket_qua_netsh(MAU_NETSH)
        self.assertEqual(len(aps_netsh), 1)
        self.assertEqual(aps_netsh[0]["bssid"], "58:c1:7a:de:f0:d1")

        res = luu_phien_da_loc(
            ten_dai="lab-a",
            nguoi_chay="mongkieu",
            ap_tho=aps_nmcli,
            ma_phien="S_TEST_QUET",
            duong_dan_cau_hinh=DUONG_DAN_LAB_YAML,
            duong_dan_log=self.log_path,
            duong_dan_csdl=self.db_path,
        )
        self.assertEqual(res["tong_ap_nghe_duoc"], 3)
        self.assertEqual(res["so_ap_lab"], 2)
        bssid_da_luu = {a["bssid"] for a in res["aps"]}
        self.assertNotIn("aa:bb:cc:dd:ee:ff", bssid_da_luu)
        self.assertIn("dac_trung", res["aps"][0])

    def test_chan_ngoai_lab_va_ghi_nhat_ky(self):
        """Từ chối dải mạng ngoài lab hoặc chưa khai báo BSSID và ghi nhật ký."""
        with self.assertRaises(PermissionError):
            kiem_tra_dai_lab("ngoai-lab", "mongkieu", DUONG_DAN_LAB_YAML, self.log_path)

        with self.assertRaises(PermissionError):
            kiem_tra_dai_lab("lab-b", "mongkieu", DUONG_DAN_LAB_YAML, self.log_path)

        self.assertTrue(self.log_path.exists())
        noi_dung_log = self.log_path.read_text(encoding="utf-8")
        self.assertIn("ngoai-lab", noi_dung_log)
        self.assertIn("lab-b", noi_dung_log)
        self.assertIn("dải chưa khai báo BSSID", noi_dung_log)

    def test_gan_nhan_duy_nhat_moi_ap(self):
        """Mỗi điểm phát trong 1 phiên có tối đa 1 nhãn và bắt buộc có lý do."""
        aps = phan_tich_ket_qua_nmcli(MAU_NMCLI)
        luu_phien_da_loc(
            "lab-a", "mongkieu", aps, ma_phien="S_TEST_NHAN",
            duong_dan_cau_hinh=DUONG_DAN_LAB_YAML, duong_dan_log=self.log_path, duong_dan_csdl=self.db_path
        )
        with self.assertRaises(ValueError):
            gan_nhan_ap("S_TEST_NHAN", "58:c1:7a:de:f0:d1", "thap", "   ", "mongkieu", self.db_path)

        gan_nhan_ap("S_TEST_NHAN", "58:c1:7a:de:f0:d1", "thap", "Lần 1", "mongkieu", self.db_path)
        gan_nhan_ap("S_TEST_NHAN", "58:c1:7a:de:f0:d1", "trung_binh", "Cập nhật lần 2", "mongkieu", self.db_path)

        with ket_noi_csdl(self.db_path) as conn:
            so_dong = conn.execute(
                "SELECT COUNT(*) FROM nhan WHERE ma_phien=? AND bssid=?",
                ("S_TEST_NHAN", "58:c1:7a:de:f0:d1"),
            ).fetchone()[0]
        self.assertEqual(so_dong, 1)

    def test_huan_luyen_du_doan_bao_cao_tong_the(self):
        """Kiểm thử toàn trình: huấn luyện lặp lại được, dự đoán mạng mở -> cao, báo cáo và xuất CSV."""
        csdl_chinh = THU_MUC_GOC / "data" / "wifi_risk.db"
        self.assertTrue(csdl_chinh.exists(), "Cần chạy scripts/khoi_tao_du_lieu_mau.py trước.")

        m1_path = self.tmp_dir / "chi_so_1.json"
        m2_path = self.tmp_dir / "chi_so_2.json"
        mod_path = self.tmp_dir / "mo_hinh.pkl"
        enc_path = self.tmp_dir / "ma_hoa.pkl"

        m1 = huan_luyen_va_danh_gia(
            hat_giong=42, ty_le_tach=0.2, duong_dan_csdl=csdl_chinh,
            duong_dan_mo_hinh=mod_path, duong_dan_ma_hoa=enc_path, duong_dan_chi_so=m1_path,
            luu_vao_csdl=False,
        )
        m2 = huan_luyen_va_danh_gia(
            hat_giong=42, ty_le_tach=0.2, duong_dan_csdl=csdl_chinh,
            duong_dan_mo_hinh=mod_path, duong_dan_ma_hoa=enc_path, duong_dan_chi_so=m2_path,
            luu_vao_csdl=False,
        )
        self.assertEqual(m1_path.read_text(encoding="utf-8"), m2_path.read_text(encoding="utf-8"))
        self.assertEqual(m1["hat_giong"], 42)
        self.assertEqual(m1["ty_le_tach"], 0.2)

        mang_mo = {
            "kenh": 6, "cuong_do_dbm": -44, "so_beacon": 121,
            "pmf_ho_tro": 0, "pmf_bat_buoc": 0, "co_wps": 0,
            "mang_mo": 1, "wep": 0, "wpa1": 0, "wpa2": 0, "wpa3": 0,
            "tkip": 0, "ccmp": 0, "evil_twin": 0,
        }
        ket_qua = du_doan_ban_ghi(mang_mo, duong_dan_mo_hinh=mod_path, duong_dan_ma_hoa=enc_path)
        self.assertEqual(ket_qua["muc_rui_ro"], "cao")
        self.assertGreaterEqual(len(ket_qua["yeu_to_giai_thich"]), 1)
        self.assertLessEqual(len(ket_qua["yeu_to_giai_thich"]), 3)

        bao_cao = lay_bao_cao_phien(
            "S20261217T090500_MAU", duong_dan_csdl=csdl_chinh, duong_dan_mo_hinh=mod_path, duong_dan_ma_hoa=enc_path
        )
        cac_nhan = {ap["nhan_nguoi_gan"] for ap in bao_cao["danh_sach_ap"]}
        self.assertEqual(cac_nhan, {"thap", "trung_binh", "cao"})

        tep_csv = xuat_bao_cao_csv(
            "S20261217T090500_MAU",
            duong_dan_xuat=self.tmp_dir / "bao_cao_mau.csv",
            duong_dan_csdl=csdl_chinh,
            duong_dan_mo_hinh=mod_path,
            duong_dan_ma_hoa=enc_path,
        )
        self.assertTrue(tep_csv.exists())
        self.assertIn("du_doan", tep_csv.read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
