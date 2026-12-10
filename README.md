# Dữ liệu mẫu — SRS-TTTN-N01: Hệ thống dự đoán rủi ro của Wi-Fi

> Toàn bộ dữ liệu là giả lập, sinh bằng chương trình với hạt giống cố định. Không có người, tổ chức hay hệ thống thật.

## Mục đích

Cung cấp cấu hình lab, đầu ra mẫu của lệnh nmcli (có lẫn AP ngoài lab để kiểm thử bộ lọc) và một tập quan sát đã gán nhãn đủ ba mức để nhóm huấn luyện thử, kiểm thử tách tập theo BSSID và kiểm thử chạy lại.

## Danh mục tệp

| Tệp | Nội dung | Phục vụ |
|---|---|---|
| `lab.yaml` | Cấu hình dải lab: lab-a có 8 BSSID; lab-b rỗng | FR-02, NFR-04 |
| `nmcli_mau/S00x.txt` | Đầu ra `nmcli -t -f SSID,BSSID,SECURITY,CHAN,SIGNAL dev wifi list` của 3 phiên, dấu ':' trong BSSID được thoát '\:', có AP ngoài lab | FR-01, FR-02 |
| `phien_quet.csv` | 12 phiên quét | DR-03, FR-07 |
| `ap_quan_sat_co_nhan.csv` | 80 lượt thấy AP, đã gán nhãn | FR-03..FR-06, FR-08 |
| `dinh_nghia_muc_rui_ro.md` | Bảng luật gán nhãn mẫu | FR-03, baseline |

## Cách sử dụng

1. Đọc dinh_nghia_muc_rui_ro.md; nhóm sửa và ký xác nhận làm định nghĩa chính thức.
2. Viết bộ phân tích đầu ra nmcli, chạy trên nmcli_mau/*.txt thay vì quét thật để kiểm thử FR-01 không cần phần cứng.
3. Kiểm thử FR-02: lọc theo lab.yaml dải lab-a; thử dải 'lab-x' (không tồn tại) phải bị từ chối và ghi nhật ký.
4. Nạp ap_quan_sat_co_nhan.csv vào cơ sở dữ liệu làm dữ liệu nhãn ban đầu; dùng GroupShuffleSplit theo bssid với seed cố định.
5. So sánh mô hình với baseline là bảng luật; khi có lab thật, thay dữ liệu bằng phiên quét của nhóm.

## Kết quả mong đợi (đáp án để kiểm thử)

| Kiểm tra | Kết quả mong đợi |
|---|---|
| Số AP ngoài lab trong nmcli_mau/S001.txt bị loại | 3 dòng (Cafe-Free, NhaHang-5G, Hang-xom) |
| Số AP lab ghi nhận ở phiên S001 | 7 |
| Phân bố nhãn toàn tập | cao: 29, thap: 32, trung_binh: 19 |
| Số BSSID khác nhau (số nhóm khi tách tập) | 8 |
| Dải 'lab-x' | Từ chối phiên, nhật ký có dải đích và lý do not_in_lab |
| Bản ghi BSSID 02:4c:41:42:00:66 | Dự đoán mong đợi: cao (yếu tố: không mã hóa, BSSID lạ trùng SSID) |

## Lưu ý

- MAC dạng 02:xx là địa chỉ quản trị cục bộ, không trùng thiết bị thật.
- Đây là dữ liệu khởi động; báo cáo cuối kỳ phải dùng dữ liệu quét thật trong lab của nhóm.

## Sinh lại dữ liệu

`python gen_data.py <thư mục đầu ra>` trong thư mục `_build` — cùng hạt giống cho cùng kết quả.
