"""Import airodump-ng sample CSV into WIFI_DESKTOP SQLite database.

Expected project layout:
  WIFI_DESKTOP/
    database.py
    nhap_du_lieu_kali.py
    du_lieu_kali/lab.yaml
    du_lieu_kali/mau/mau-01.csv

Only BSSIDs declared in the selected lab range are stored. No risk labels are
invented; unavailable features remain NULL for later enrichment/review.
"""
from __future__ import annotations
import argparse
import csv
from datetime import datetime
from pathlib import Path

import yaml
import database

BASE = Path(__file__).resolve().parent


def read_lab_bssids(lab_file: Path, range_name: str) -> set[str]:
    with lab_file.open("r", encoding="utf-8") as f:
        config = yaml.safe_load(f) or {}
    ranges = config.get("ranges", {})
    if range_name not in ranges:
        raise SystemExit(f"Không tìm thấy dải '{range_name}' trong {lab_file}")
    allowed = {str(x).strip().lower() for x in ranges[range_name].get("bssid", [])}
    if not allowed:
        raise SystemExit(f"Dải '{range_name}' chưa khai báo BSSID")
    return allowed


def as_int(value: str | None):
    value = (value or "").strip()
    if not value:
        return None
    try:
        return int(value)
    except ValueError:
        return None


def main():
    parser = argparse.ArgumentParser(description="Nhập CSV mẫu Kali vào SQLite")
    parser.add_argument("--csv", default="du_lieu_kali/mau/mau-01.csv")
    parser.add_argument("--lab", default="du_lieu_kali/lab.yaml")
    parser.add_argument("--range", default="lab-a")
    parser.add_argument("--user", default="sinh_vien")
    args = parser.parse_args()

    csv_file = (BASE / args.csv).resolve()
    lab_file = (BASE / args.lab).resolve()
    if not csv_file.is_file():
        raise SystemExit(f"Không tìm thấy CSV: {csv_file}")
    if not lab_file.is_file():
        raise SystemExit(f"Không tìm thấy lab.yaml: {lab_file}")

    allowed = read_lab_bssids(lab_file, args.range)
    database.init_db()
    session_id = database.create_session(
        lab_range=args.range,
        source="Kali airodump-ng CSV mẫu",
        operator=args.user,
        note=f"Nhập từ {csv_file.name}; dữ liệu mẫu, chưa gán nhãn rủi ro.",
    )

    kept = dropped = 0
    with csv_file.open("r", encoding="utf-8-sig", newline="") as f:
        # Chỉ đọc phần AP; bỏ hoàn toàn phần Station để không lưu dữ liệu thiết bị người dùng.
        content = f.read()
        ap_content = content.split("\nStation MAC", 1)[0]
        lines = (line for line in ap_content.splitlines() if line.strip())
        reader = csv.DictReader(lines, skipinitialspace=True)
        for raw in reader:
            row = {(k or "").strip(): (v or "").strip() for k, v in raw.items() if k}
            bssid = row.get("BSSID", "").lower()
            if not bssid:
                continue
            if bssid not in allowed:
                dropped += 1
                continue

            privacy = row.get("Privacy", "").upper().split()
            cipher = row.get("Cipher", "").upper().split()
            auth = row.get("Authentication", "").upper().split()
            power = as_int(row.get("Power"))
            if power == -1:
                power = None

            features = {
                "kenh": as_int(row.get("channel")),
                "cuong_do_dbm": power,
                "so_beacon": as_int(row.get("# beacons")),
                # CSV mẫu không có thông tin PMF/WPS; để NULL, không tự suy đoán.
                "pmf_ho_tro": None,
                "pmf_bat_buoc": None,
                "co_wps": None,
                "mang_mo": int("OPN" in privacy or not privacy),
                "wep": int("WEP" in privacy),
                "wpa1": int("WPA" in privacy or "WPA1" in privacy),
                "wpa2": int("WPA2" in privacy),
                "wpa3": int("WPA3" in privacy),
                "tkip": int("TKIP" in cipher),
                "ccmp": int("CCMP" in cipher),
                # Chưa có căn cứ đánh dấu Evil Twin chỉ từ một dòng CSV.
                "evil_twin": None,
            }
            database.save_observation(
                session_id=session_id,
                ssid=row.get("ESSID", ""),
                bssid=bssid,
                features=features,
                label=None,
                label_source=None,
                label_reason=None,
                raw_data={"privacy": row.get("Privacy", ""),
                          "cipher": row.get("Cipher", ""),
                          "authentication": row.get("Authentication", ""),
                          "source_file": csv_file.name},
            )
            kept += 1

    print(f"Đã nhập xong. Mã phiên: {session_id}")
    print(f"AP thuộc lab đã lưu: {kept}")
    print(f"AP ngoài lab đã loại: {dropped}")
    print("Nhãn rủi ro: chưa gán (đúng chủ ý, cần bước gán nhãn riêng).")
    print("Lưu ý: PMF, WPS và Evil Twin không có đủ dữ liệu nên để trống.")


if __name__ == "__main__":
    main()
