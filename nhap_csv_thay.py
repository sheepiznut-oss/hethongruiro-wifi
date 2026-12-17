
import csv
import database

TEN_FILE = "wifi_ap_da_loc.csv"

def so_nguyen(value):
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None

def co_chua(text, keyword):
    return keyword in str(text).upper()

# Tao phien nhap du lieu rieng
session_id = database.create_session(
    lab_range="DU_LIEU_GIAO_VIEN",
    source="airodump_csv",
    note="Du lieu CSV do giao vien cung cap"
)

dem = 0

with open(TEN_FILE, "r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)

    for row in reader:
        privacy = (row.get("Privacy") or "").upper()
        cipher = (row.get("Cipher") or "").upper()

        features = {
            "kenh": so_nguyen(row.get("channel")),
            "cuong_do_dbm": so_nguyen(row.get("Power")),
            "so_beacon": so_nguyen(row.get("# beacons")),

            # CSV khong co cac thong tin nay
            "pmf_ho_tro": None,
            "pmf_bat_buoc": None,
            "co_wps": None,
            "evil_twin": None,

            "mang_mo": int(privacy == "OPN"),
            "wep": int("WEP" in privacy),
            "wpa1": int(
                "WPA" in privacy and "WPA2" not in privacy
                and "WPA3" not in privacy
            ),
            "wpa2": int("WPA2" in privacy),
            "wpa3": int("WPA3" in privacy),
            "tkip": int("TKIP" in cipher),
            "ccmp": int("CCMP" in cipher)
        }

        bssid = (row.get("BSSID") or "").strip()
        ssid = (row.get("ESSID") or "").strip()

        if not bssid:
            continue

        database.save_observation(
            bssid=bssid,
            ssid=ssid,
            session_id=session_id,
            features=features,
            label=None,
            raw_data=row
        )

        dem += 1

print("DA NHAP DU LIEU THANH CONG!")
print("Ma phien:", session_id)
print("So AP da nhap:", dem)
print("Nhan rui ro: chua gan")
