import database

rows = database.get_prediction_history()

if not rows:
    print("CHUA CO LICH SU DU DOAN")
else:
    for r in rows:
        print("ID:", r["id"])
        print("Wi-Fi:", r["ssid"])
        print("BSSID:", r["bssid"])
        print("MUC RUI RO:", r["predicted_label"].upper())
        print("MO HINH:", r["model_version"])
        print("THOI GIAN:", r["predicted_at"])
        print("-" * 40)