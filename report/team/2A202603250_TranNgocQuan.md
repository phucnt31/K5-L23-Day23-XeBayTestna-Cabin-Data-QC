# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Trần Ngọc Quân - 2A202603250   Ngày: 9/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest (56 phiếu, 15 ô ma trận) | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 4 clip / 40 frame | 23 | 16 |
| OMS (Bài 1, 2, 4) | 20 ảnh / 87 nhãn | 12 | 9 |

## 2. Người xem gì
- Đã mở ảnh/video: 30 cờ (cách chọn: toàn bộ 10/10 cờ OMS mức cao + lấy mẫu ngẫu nhiên 10 cờ DMS và 10 cờ Hồ sơ/OMS mức trung bình–thấp).
- Trong số đã mở: 28 lỗi thật, 2 hợp lệ -> precision ước lượng = 93,3%.
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): 12 mục (6 ảnh OMS, 4 clip DMS, 2 hồ sơ), thấy 0 lỗi -> ước lượng lỗi lọt thấp (< 5% ở các lỗi hình học/logic cơ bản, chưa loại trừ lỗi thị giác tinh)

## 3. Rủi ro đã biết (nói thật phần còn lọt)
Loại lỗi script không thấy được: Bbox vẽ lỏng hoặc cắt lẹm cơ thể; bỏ sót hoàn toàn person/item nằm ngoài ghế trẻ em; gán sai nhãn head/gaze/mouth trong tập giá trị hợp lệ (ví dụ nhầm gaze=road với mirror); landmark trôi chậm dần qua nhiều frame; phiếu đồng ý ký lùi ngày hoặc lộ PII trong âm thanh/hình ảnh gốc.

Quy tắc còn báo nhầm nhiều: Quy tắc ghe_tre_khong_tre (do chỉ đọc JSON nên báo nhầm cả ghế trẻ em trống thật -> giữ mức thap để người mở ảnh lọc thủ công hoặc kết hợp model detect người ở bản sau); quy tắc mar_vs_nhan (dễ báo nhầm khi tài xế nói to/cười kéo dài -> bắt buộc mở frame xác nhận trước khi sửa).
