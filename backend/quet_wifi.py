import csv
import datetime as dt
import platform
import re
import subprocess
from pathlib import Path
from typing import Any, Optional

from .cau_hinh import (
    DUONG_DAN_LAB_YAML,
    DUONG_DAN_NHAT_KY_TU_CHOI,
    dam_bao_thu_muc,
    lay_danh_sach_bssid_hop_le,
)
from .co_so_du_lieu import ket_noi_csdl, khoi_tao_csdl
from .dac_trung import chuyen_ban_ghi_ap_thanh_dac_trung


def _thoi_diem_hien_tai() -> str:
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=7))).isoformat(timespec="seconds")


def ghi_nhat_ky_tu_choi(
    ten_dai: str,
    nguoi_chay: str,
    ly_do: str,
    duong_dan_log: Path = DUONG_DAN_NHAT_KY_TU_CHOI,
) -> None:
    """Ghi nhật ký mọi phiên quét bị từ chối kèm dải mạng và lý do."""
    dam_bao_thu_muc()
    duong_dan_log.parent.mkdir(parents=True, exist_ok=True)
    can_tieu_de = not duong_dan_log.exists() or duong_dan_log.stat().st_size == 0
    with open(duong_dan_log, "a", encoding="utf-8", newline="") as f:
        if can_tieu_de:
            f.write("thoi_diem,dai_dich,nguoi_chay,ly_do\n")
        f.write(f"{_thoi_diem_hien_tai()},{ten_dai},{nguoi_chay},{ly_do}\n")


def kiem_tra_dai_lab(
    ten_dai: str,
    nguoi_chay: str,
    duong_dan_cau_hinh: Path = DUONG_DAN_LAB_YAML,
    duong_dan_log: Path = DUONG_DAN_NHAT_KY_TU_CHOI,
) -> tuple[set[str], set[str], dict]:
    """Từ chối phiên quét nếu dải mạng không có trong cấu hình lab hoặc chưa khai báo BSSID."""
    hop_le, gia_mao, rng = lay_danh_sach_bssid_hop_le(ten_dai, duong_dan_cau_hinh)
    if not rng:
        ly_do = "dải không thuộc cấu hình phòng lab"
        ghi_nhat_ky_tu_choi(ten_dai, nguoi_chay, ly_do, duong_dan_log)
        raise PermissionError(f"Từ chối phiên quét: {ly_do} ({ten_dai})")
    if not hop_le:
        ly_do = "dải chưa khai báo BSSID"
        ghi_nhat_ky_tu_choi(ten_dai, nguoi_chay, ly_do, duong_dan_log)
        raise PermissionError(f"Từ chối phiên quét: {ly_do} ({ten_dai})")
    return hop_le, gia_mao, rng


def phan_tich_ket_qua_nmcli(van_ban: str, thoi_diem: Optional[str] = None) -> list[dict[str, Any]]:
    """Phân tích đầu ra lệnh nmcli trên Linux."""
    ts = thoi_diem or _thoi_diem_hien_tai()
    danh_sach_ap: list[dict[str, Any]] = []
    for raw_line in van_ban.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        parts = re.split(r"(?<!\\):", line)
        if len(parts) < 5:
            continue
        ssid = parts[0].replace(r"\:", ":").strip()
        bssid = parts[1].replace(r"\:", ":").strip().lower()
        security = parts[2].replace(r"\:", ":").strip() or "--"
        try:
            kenh = int(parts[3].strip())
        except ValueError:
            kenh = 0
        try:
            sig_pct = float(parts[4].strip())
            cuong_do_dbm = round((sig_pct / 2.0) - 100.0, 1)
        except ValueError:
            cuong_do_dbm = None
        danh_sach_ap.append({
            "ssid": ssid,
            "bssid": bssid,
            "ma_hoa": security,
            "kenh": kenh,
            "cuong_do_dbm": cuong_do_dbm,
            "cipher": "CCMP" if "WPA2" in security.upper() or "WPA3" in security.upper() else "",
            "xac_thuc": "SAE" if "WPA3" in security.upper() else ("PSK" if "WPA" in security.upper() else ""),
            "so_beacon": 1,
            "pmf_ho_tro": 1 if "WPA3" in security.upper() else 0,
            "pmf_bat_buoc": 1 if "WPA3" in security.upper() else 0,
            "co_wps": 0,
            "thoi_diem": ts,
        })
    return danh_sach_ap


def phan_tich_ket_qua_netsh(van_ban: str, thoi_diem: Optional[str] = None) -> list[dict[str, Any]]:
    """Phân tích đầu ra lệnh netsh wlan show networks mode=bssid trên Windows."""
    ts = thoi_diem or _thoi_diem_hien_tai()
    danh_sach_ap: list[dict[str, Any]] = []
    ssid_hien_tai = ""
    ma_hoa_hien_tai = "--"
    cipher_hien_tai = ""
    ap_hien_tai: Optional[dict[str, Any]] = None

    def luu_tam_ap():
        nonlocal ap_hien_tai
        if ap_hien_tai and ap_hien_tai.get("bssid"):
            danh_sach_ap.append(ap_hien_tai)
        ap_hien_tai = None

    for raw_line in van_ban.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        m_ssid = re.match(r"^SSID\s+\d+\s*:\s*(.*)$", line, re.IGNORECASE)
        if m_ssid:
            luu_tam_ap()
            ssid_hien_tai = m_ssid.group(1).strip()
            ma_hoa_hien_tai = "--"
            cipher_hien_tai = ""
            continue
        m_auth = re.match(r"^Authentication\s*:\s*(.+)$", line, re.IGNORECASE)
        if m_auth:
            auth_val = m_auth.group(1).strip()
            if "WPA3" in auth_val.upper():
                ma_hoa_hien_tai = "WPA3"
            elif "WPA2" in auth_val.upper():
                ma_hoa_hien_tai = "WPA2"
            elif "WPA" in auth_val.upper():
                ma_hoa_hien_tai = "WPA1"
            elif "WEP" in auth_val.upper():
                ma_hoa_hien_tai = "WEP"
            elif "OPEN" in auth_val.upper():
                ma_hoa_hien_tai = "--"
            else:
                ma_hoa_hien_tai = auth_val
            continue
        m_enc = re.match(r"^Encryption\s*:\s*(.+)$", line, re.IGNORECASE)
        if m_enc:
            cipher_hien_tai = m_enc.group(1).strip()
            continue
        m_bssid = re.match(r"^BSSID\s+\d+\s*:\s*([0-9a-fA-F:]{17})$", line, re.IGNORECASE)
        if m_bssid:
            luu_tam_ap()
            ap_hien_tai = {
                "ssid": ssid_hien_tai,
                "bssid": m_bssid.group(1).strip().lower(),
                "ma_hoa": ma_hoa_hien_tai,
                "kenh": 0,
                "cuong_do_dbm": None,
                "cipher": cipher_hien_tai,
                "xac_thuc": "PSK" if "WPA" in ma_hoa_hien_tai.upper() else "",
                "so_beacon": 1,
                "pmf_ho_tro": 1 if "WPA3" in ma_hoa_hien_tai.upper() else 0,
                "pmf_bat_buoc": 1 if "WPA3" in ma_hoa_hien_tai.upper() else 0,
                "co_wps": 0,
                "thoi_diem": ts,
            }
            continue
        if ap_hien_tai is not None:
            m_sig = re.match(r"^Signal\s*:\s*(\d+)%", line, re.IGNORECASE)
            if m_sig:
                pct = float(m_sig.group(1))
                ap_hien_tai["cuong_do_dbm"] = round((pct / 2.0) - 100.0, 1)
                continue
            m_ch = re.match(r"^Channel\s*:\s*(\d+)", line, re.IGNORECASE)
            if m_ch:
                ap_hien_tai["kenh"] = int(m_ch.group(1))
                continue
    luu_tam_ap()
    return danh_sach_ap


def _chuan_hoa_ma_hoa(priv: str) -> str:
    p = priv.upper()
    parts = []
    if "WEP" in p:
        parts.append("WEP")
    if re.search(r"(^|\s)WPA($|\s)", p):
        parts.append("WPA1")
    if "WPA2" in p:
        parts.append("WPA2")
    if "WPA3" in p:
        parts.append("WPA3")
    return " ".join(parts) if parts else "--"


def phan_tich_csv_airodump(duong_dan_csv: Path, thoi_diem: Optional[str] = None) -> list[dict[str, Any]]:
    """Phân tích bảng điểm phát từ tệp CSV của airodump-ng (bỏ qua bảng Station MAC)."""
    ts = thoi_diem or _thoi_diem_hien_tai()
    danh_sach_ap: list[dict[str, Any]] = []
    with open(duong_dan_csv, "r", encoding="utf-8", errors="replace") as f:
        lines = [ln.rstrip("\r\n") for ln in f]

    trong_bang_ap = False
    for line in lines:
        if line.startswith("BSSID,"):
            trong_bang_ap = True
            continue
        if trong_bang_ap:
            if not line.strip():
                break
            cols = next(csv.reader([line]))
            if len(cols) < 14:
                continue
            bssid = cols[0].strip().lower()
            if not re.match(r"^[0-9a-f]{2}(:[0-9a-f]{2}){5}$", bssid):
                continue
            try:
                kenh = int(cols[3].strip())
            except ValueError:
                kenh = 0
            ma_hoa = _chuan_hoa_ma_hoa(cols[5].strip())
            cipher = cols[6].strip()
            xac_thuc = cols[7].strip()
            pwr_str = cols[8].strip()
            cuong_do_dbm = None if pwr_str in ("", "-1") else float(pwr_str)
            try:
                so_beacon = int(cols[9].strip())
            except ValueError:
                so_beacon = 0
            try:
                id_len = int(cols[12].strip())
            except ValueError:
                id_len = 0
            essid = cols[13]
            if essid.startswith(" "):
                essid = essid[1:]
            if id_len > 0:
                essid = essid[:id_len]
            last_seen = cols[2].strip() or ts
            danh_sach_ap.append({
                "ssid": essid.strip(),
                "bssid": bssid,
                "ma_hoa": ma_hoa,
                "kenh": kenh,
                "cuong_do_dbm": cuong_do_dbm,
                "cipher": cipher,
                "xac_thuc": xac_thuc,
                "so_beacon": so_beacon,
                "pmf_ho_tro": 1 if "WPA3" in ma_hoa else 0,
                "pmf_bat_buoc": 1 if "WPA3" in ma_hoa else 0,
                "co_wps": 0,
                "thoi_diem": last_seen,
            })
    return danh_sach_ap


def quet_thu_dong_he_dieu_hanh() -> list[dict[str, Any]]:
    """Quét Wi-Fi thụ động chỉ đọc bằng công cụ hệ điều hành (không phát gói tin chủ động)."""
    he_dieu_hanh = platform.system().lower()
    if he_dieu_hanh == "windows":
        proc = subprocess.run(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Lỗi chạy netsh: {proc.stderr or proc.stdout}")
        return phan_tich_ket_qua_netsh(proc.stdout)
    else:
        proc = subprocess.run(
            ["nmcli", "-t", "-f", "SSID,BSSID,SECURITY,CHAN,SIGNAL", "dev", "wifi", "list", "--rescan", "yes"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=20,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"Lỗi chạy nmcli: {proc.stderr or proc.stdout}")
        return phan_tich_ket_qua_nmcli(proc.stdout)


def luu_phien_da_loc(
    nguoi_chay: str,
    ap_tho: list[dict[str, Any]],
    ten_dai: str = "tat_ca",
    ma_phien: Optional[str] = None,
    nguon_du_lieu: str = "scan",
    duong_dan_csdl: Optional[Path] = None,
) -> dict[str, Any]:
    """Lưu toàn bộ các điểm phát Wi-Fi thu thập được vào CSDL (không lọc theo dải lab)."""
    khoi_tao_csdl(duong_dan_csdl)

    id_phien = ma_phien or ("S" + dt.datetime.now().strftime("%Y%m%dT%H%M%S"))
    thoi_diem = _thoi_diem_hien_tai()

    danh_sach_ap: list[dict[str, Any]] = []
    for ap in ap_tho:
        bssid = str(ap.get("bssid") or "").strip().lower()
        if not bssid:
            continue
        ap_copy = dict(ap)
        ap_copy["bssid"] = bssid
        ap_copy["evil_twin"] = int(ap.get("evil_twin") or 0)
        ap_copy["dac_trung"] = chuyen_ban_ghi_ap_thanh_dac_trung(ap_copy)
        danh_sach_ap.append(ap_copy)

    with ket_noi_csdl(duong_dan_csdl) as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO phien_quet (ma_phien, dai_mang, thoi_diem, nguoi_chay, nguon_du_lieu)
            VALUES (?, ?, ?, ?, ?)
            """,
            (id_phien, ten_dai, thoi_diem, nguoi_chay, nguon_du_lieu),
        )
        for ap in danh_sach_ap:
            conn.execute(
                """
                INSERT OR REPLACE INTO diem_truy_cap (
                    ma_phien, ssid, bssid, ma_hoa, kenh, cuong_do_dbm,
                    cipher, xac_thuc, so_beacon, pmf_ho_tro, pmf_bat_buoc,
                    co_wps, evil_twin, thoi_diem
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    id_phien,
                    ap.get("ssid", ""),
                    ap["bssid"],
                    ap.get("ma_hoa", "--"),
                    int(ap.get("kenh") or 0),
                    ap.get("cuong_do_dbm"),
                    ap.get("cipher", ""),
                    ap.get("xac_thuc", ""),
                    int(ap.get("so_beacon") or 0),
                    int(ap.get("pmf_ho_tro") or 0),
                    int(ap.get("pmf_bat_buoc") or 0),
                    int(ap.get("co_wps") or 0),
                    int(ap.get("evil_twin") or 0),
                    ap.get("thoi_diem") or thoi_diem,
                ),
            )

    return {
        "ma_phien": id_phien,
        "dai_mang": ten_dai,
        "thoi_diem": thoi_diem,
        "nguoi_chay": nguoi_chay,
        "tong_ap_nghe_duoc": len(ap_tho),
        "so_ap_lab": len(danh_sach_ap),
        "aps": danh_sach_ap,
    }


def chay_quet_truc_tiep(
    nguoi_chay: str,
    ten_dai: str = "tat_ca",
    duong_dan_csdl: Optional[Path] = None,
) -> dict[str, Any]:
    """Quét Wi-Fi thụ động toàn bộ điểm phát xung quanh và lưu kết quả vào CSDL."""
    ap_tho = quet_thu_dong_he_dieu_hanh()
    return luu_phien_da_loc(
        nguoi_chay=nguoi_chay,
        ap_tho=ap_tho,
        ten_dai=ten_dai,
        nguon_du_lieu="os_scan",
        duong_dan_csdl=duong_dan_csdl,
    )


def nhap_phien_csv_airodump(
    duong_dan_csv: Path,
    nguoi_chay: str,
    ten_dai: str = "tat_ca",
    ma_phien: Optional[str] = None,
    duong_dan_csdl: Optional[Path] = None,
) -> dict[str, Any]:
    """Nạp toàn bộ điểm phát từ tệp CSV của airodump-ng vào SQLite."""
    ap_tho = phan_tich_csv_airodump(Path(duong_dan_csv))
    id_suy_dien = ma_phien or Path(duong_dan_csv).stem.replace("-01", "")
    return luu_phien_da_loc(
        nguoi_chay=nguoi_chay,
        ap_tho=ap_tho,
        ten_dai=ten_dai,
        ma_phien=id_suy_dien,
        nguon_du_lieu=f"airodump_csv:{Path(duong_dan_csv).name}",
        duong_dan_csdl=duong_dan_csdl,
    )
