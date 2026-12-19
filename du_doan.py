"""
Điểm vào dòng lệnh (CLI) cho dự đoán rủi ro Wi-Fi.
Nhận vào chuỗi JSON mã hóa Base64 UTF-8 gồm 14 đặc trưng Wi-Fi.
In ra JSON gồm mức rủi ro dự đoán, xác suất và tối đa 3 yếu tố giải thích.
"""
import base64
import json
import sys

from backend.du_doan_mo_hinh import du_doan_ban_ghi


def chinh() -> None:
    if len(sys.argv) < 2:
        print("Cách dùng: python du_doan.py <chuoi_json_base64>", file=sys.stderr)
        sys.exit(1)

    chuoi_json = base64.b64decode(sys.argv[1]).decode("utf-8")
    du_lieu = json.loads(chuoi_json)
    ket_qua = du_doan_ban_ghi(du_lieu)
    print(json.dumps(ket_qua, ensure_ascii=False))


if __name__ == "__main__":
    chinh()
