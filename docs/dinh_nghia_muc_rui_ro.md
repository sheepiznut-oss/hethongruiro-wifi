# Định nghĩa mức rủi ro Wi-Fi (SRS-TTTN-N01)

Nhóm thực hiện: **Nhóm 1** — Nguyễn Thị Mộng Kiều (DH52300975), Trần Hải Yến (DH52302382).  
Áp dụng thống nhất cho toàn bộ quá trình gán nhãn (FR-03), đánh giá bộ luật mốc (baseline) và huấn luyện mô hình học máy (FR-04..FR-08).

## 1. Bảng luật phân loại 3 mức rủi ro

| Mức rủi ro | Mã nhãn | Điều kiện (chỉ cần thỏa ít nhất một điều kiện) |
|---|---|---|
| **Cao** | `cao` | Mạng mở (không mã hóa, `OPN`/`--`); sử dụng `WEP`; hoặc SSID trùng mạng hợp lệ nhưng BSSID không nằm trong danh sách AP hợp lệ (dấu hiệu giả mạo / Evil Twin). |
| **Trung bình** | `trung_binh` | Còn sử dụng `WPA1` hoặc `TKIP`; hoặc `WPA2` nhưng phát trên kênh 2.4 GHz chồng lấn (không thuộc các kênh `1, 6, 11`); hoặc bật `WPS` (`co_wps=1`). |
| **Thấp** | `thap` | `WPA2-AES (CCMP)` hoặc `WPA3 (SAE/CCMP)` phát trên kênh không chồng lấn (`1, 6, 11` ở 2.4 GHz hoặc kênh 5 GHz), không bật WPS, không có dấu hiệu Evil Twin. |

## 2. Danh sách AP được phép thu thập (`lab.yaml`)

- **Dải `lab-a` (32 BSSID thu thập thực tế — đủ 3 mức rủi ro):**
  - **11 BSSID `STU_*` tiêu biểu** (đã được giảng viên cho phép thu thập thụ động):
    - 10 BSSID `STU_2`, `STU_HOI_NGHI` (`WPA2 / CCMP / PSK` trên kênh `1, 6, 11`) → **`thap`**.
    - 1 BSSID `STU_7` (`58:d9:d5:00:d3:74`, phát trên **kênh 3** chồng lấn) → **`trung_binh`**.
  - **21 BSSID đa dạng từ phiên `S20261210T061614`:**
    - 6 BSSID mạng mở `OPN` (`AEON VN FREE WIFI`, `AEON-HHT`, `Swensen's Guest`, `MLB_Guest`, `GGG CRYSTAL JADE`, `Decathlon Free Wi-Fi`) → **`cao`**.
    - 10 BSSID còn `WPA1` (`TK21-Noibo`), dùng `TKIP` (`FC-*`, `IPCWiFi02892E`), hoặc phát trên kênh chồng lấn `CH 3` (`VuongDinh`, `AON-CROCODILE`) → **`trung_binh`**.
    - 5 BSSID dùng `WPA2-CCMP` hoặc `WPA3-SAE` trên kênh `1, 6, 11` (`LAB-PHONE`, `CPS01993`, `StaffGC`, `GONGCHA`, `ZZZENDOMALL2F`) → **`thap`**.
- **Dải `lab-mau` (8 BSSID mẫu bổ sung `WEP` & `Evil Twin`):** `02:4c:41:42:00:01` … `02:4c:41:42:00:08`, trong đó `02:4c:41:42:00:66` là AP giả lập Evil Twin (trùng SSID `LAB-SECURE`) và `02:4c:41:42:00:08` là mạng `WEP` → **`cao`**.
- **Dải `lab-b`:** danh sách rỗng (`[]`), dùng để kiểm thử quy tắc từ chối `FR-02` và ghi nhật ký `NFR-04`.
