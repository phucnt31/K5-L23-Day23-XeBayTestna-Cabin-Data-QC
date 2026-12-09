# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: ……   Ngày: ……   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | … dòng | … | … |
| DMS (frame, sự kiện, Bài 3) | … clip / … frame | … | … |
| OMS (Bài 1, 2, 4) | … ảnh / … nhãn | … | … |

## 2. Người xem gì
- Đã mở ảnh/video: … cờ (cách chọn: tất cả cờ OMS mức cao + mẫu các phần còn lại; tổng ít nhất 20 cờ).
- Trong số đã mở: … lỗi thật, … hợp lệ  ->  precision ước lượng = … %.
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): … mục, thấy … lỗi -> ước lượng lỗi lọt ≈ …

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: … (ví dụ: box lỏng, nhãn thiếu hẳn, …)
- Quy tắc còn báo nhầm nhiều: … (vì sao, định sửa thế nào)

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: ……
- Lý do (dẫn mã issue): ……
- Việc phải xong trước khi gửi khách: ……
