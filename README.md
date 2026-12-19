# Hệ thống Dự đoán Rủi ro Wi-Fi (SRS-TTTN-N01)

**Nhóm thực hiện:** Nhóm 1  
- **Nguyễn Thị Mộng Kiều (DH52300975):** Thu thập, chặn ngoài lab, gán nhãn, kho phiên quét & báo cáo (`FR-01, FR-02, FR-03, FR-07, NFR-04`).
- **Trần Hải Yến (DH52302382):** Tách tập, huấn luyện, dự đoán, giải thích AI & chạy lại (`FR-04, FR-05, FR-06, FR-08`).

## 1. Môi trường & Phiên bản công cụ thực dùng (NFR-03)
- **Java JDK:** 21 (`javac` / `java` — giao diện Desktop Swing `IF-01..IF-04`)
- **Python:** 3.14.0 (`pandas==3.1.1`, `scikit-learn==1.9.0`, `joblib==1.6.0`, `PyYAML==6.0.4`)
- **CSDL:** SQLite 3 (`data/wifi_risk.db` — bảng `DR-01..DR-04`)

## 2. Tuân thủ an toàn & phạm vi (NFR-01, NFR-02)
- Ứng dụng chỉ đọc kết quả quét thụ động (`netsh` trên Windows, `nmcli` trên Linux, hoặc nạp bảng AP từ CSV `airodump-ng` đã bỏ bảng `STATION`), **không phát gói giả mạo và không phá mạng** (`NFR-01`).
- Chỉ các BSSID khai báo trong `lab.yaml` mới được phép lưu; mọi dải không có trong cấu hình hoặc rỗng (`lab-b`) đều bị từ chối và ghi vào `logs/tu_choi.log` (`FR-02`, `NFR-04`).
- Dải `lab-a` gồm 40 BSSID mạng `STU_*` đã được giảng viên hướng dẫn cho phép thu thập thụ động; dải `lab-mau` dùng làm phiên mẫu đủ 3 mức nhãn (`thap`, `trung_binh`, `cao`) theo tiêu chí SRS 4.1.

## 3. Lệnh cài đặt, quét, đánh giá và chạy ứng dụng

### Cài đặt thư viện Python
```bash
pip install -r requirements.txt
```

### Khởi tạo dữ liệu mẫu + huấn luyện mô hình ban đầu
```bash
python scripts/seed_data.py
```

### Chạy quét thụ động qua CLI (FR-01, FR-02)
```bash
# Quét dải lab-a hợp lệ
python -m backend.cli scan_live eyJkYWlfbWFuZyI6ImxhYi1hIiwibmd1b2lfY2hheSI6Im1vbmdraWV1In0=
```

### Chạy huấn luyện & đánh giá lại mô hình (FR-04, FR-08)
```bash
python -c "from backend.train import train_and_evaluate; print(train_and_evaluate(seed=42, test_size=0.2))"
```

### Chạy bộ kiểm thử tự động SRS (FR-01..FR-08, NFR-04)
```bash
python -m unittest tests/test_srs.py -v
```

### Biên dịch và chạy giao diện Desktop Java Swing (`IF-01..IF-04`)
```bash
javac -encoding UTF-8 -d frontend frontend/MiniJson.java frontend/PythonBridge.java frontend/Main.java
java -cp frontend Main
```
