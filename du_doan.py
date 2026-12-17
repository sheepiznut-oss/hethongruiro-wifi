import sys
import json
import base64
import pandas as pd
import joblib

# Doc mo hinh
model = joblib.load("mo_hinh_wifi.pkl")
encoder = joblib.load("ma_hoa_nhan.pkl")

# Nhan du lieu JSON tu Java


json_data = base64.b64decode(sys.argv[1]).decode("utf-8")
data = json.loads(json_data)
# Tao du lieu dau vao gom 14 dac trung
cot = [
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
    "evil_twin"
]

du_lieu = pd.DataFrame([data], columns=cot)

# Du doan
ket_qua = model.predict(du_lieu)
nhan = encoder.inverse_transform(ket_qua)

# Chi in ket qua de Java doc
print(nhan[0])
