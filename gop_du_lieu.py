import csv
import glob
import os

ap_file = "du_lieu/ap_quan_sat_airodump.csv"
output_file = "du_lieu/wifi_tong_hop.csv"

with open(ap_file, encoding="utf-8-sig") as f:
    aps = list(csv.DictReader(f))

beacon_map = {}

for file in glob.glob("du_lieu/dac_trung_beacon_*.csv"):
    with open(file, encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            bssid = row["bssid"].strip().lower()
            beacon_map[bssid] = row

rows = []

for ap in aps:
    bssid = ap["bssid"].strip().lower()
    beacon = beacon_map.get(bssid)

    if beacon is None:
        continue

    rows.append({
        **ap,
        "akm": beacon["akm"],
        "cipher_cap": beacon["cipher_cap"],
        "cipher_nhom": beacon["cipher_nhom"],
        "pmf_ho_tro": beacon["pmf_ho_tro"],
        "pmf_bat_buoc": beacon["pmf_bat_buoc"],
        "wps": beacon["wps"]
    })

if rows:
    with open(output_file, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)

print("So AP ghep thanh cong:", len(rows))
print("Da tao:", output_file)
