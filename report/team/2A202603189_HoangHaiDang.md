# Báo cáo cá nhân · Day 23

- MSSV: `2A202603189`
- Họ và tên: Hoàng Hải Đăng
- Tên nhóm: Xe bay testna (`K5-L23`)

## Phần việc và bằng chứng

1. **Hoàn thiện script QC phần DMS trong [src/kiem_cabin.py](file:///D:/K5-L23-Day23-XeBayTestna-Cabin-Data-QC/src/kiem_cabin.py)**:
   - [`todo3_dms_su_kien_vs_frame`](file:///D:/K5-L23-Day23-XeBayTestna-Cabin-Data-QC/src/kiem_cabin.py):
     - Đối chiếu hai chiều giữa `events.csv` và `frames.csv`: kiểm tra sự kiện `eyes_closed` không được chứa frame `eye=open` (`su_kien_vs_frame`, bỏ qua sự kiện ngắn/đảo đã bắt ở `dms_bang_su_kien` để tránh cờ nhầm chớp mắt), sự kiện `yawn`/`phone` phải có ít nhất 1/2 frame khớp `mouth=yawn`/`gaze=phone` (`su_kien_vs_frame`).
     - Kiểm tra đoạn nhãn frame liên tục (`eye=closed >= 16`, `mouth=yawn >= 30`, `gaze=phone >= 30`) bằng `runs()` mà không có sự kiện cùng loại phủ ít nhất 1/2 (`frame_thieu_su_kien`).
     - Bổ sung kiểm tra giá trị ngoài `GIA_TRI` (`gia_tri_khong_hop_le`) và hai sự kiện cùng loại chồng lấn (`chong_lan`).
   - [`todo4_dms_ear`](file:///D:/K5-L23-Day23-XeBayTestna-Cabin-Data-QC/src/kiem_cabin.py):
     - Tính EAR từng mắt (`mattrai`, `matphai`) bằng `ear_mat()`, lấy trung vị EAR ở các frame `eye=open` của **chính clip đó** làm ngưỡng mở mắt, rồi cờ các đoạn `>= 5` frame có `eye=open` nhưng `EAR < 45%` mức mở cho từng mắt riêng biệt (`ear_vs_nhan`).
   - [`tuychon_dms_mar_kich_ban`](file:///D:/K5-L23-Day23-XeBayTestna-Cabin-Data-QC/src/kiem_cabin.py) (Tuỳ chọn 2):
     - Tính `mar()` trên môi trong (42/46, 44/48), cờ đoạn `>= 10` frame có `MAR > 0.50` nhưng `mouth != "yawn"` (`mar_vs_nhan`).
     - Đối chiếu số sự kiện kỳ vọng trong `hoso/kich_ban.csv` (cột `su_kien_ky_vong`) với số sự kiện thực tế trong `events.csv` theo từng clip (`lech_kich_ban`, `vi_tri` để trống).

2. **Kiểm thử trên lô luyện `luyen/CAB-L01` và lô chấm `lo/CAB-B01`**:
   - Chạy `python src/cham_report.py` trên `luyen/CAB-L01`: đạt **100.0% precision** phần bắt buộc, bắt đủ 100% lỗi DMS thuộc TODO-3 & TODO-4 (`end_nho_hon_start`: 1/1, `ngap_lech`: 1/1, `nham_khong_su_kien`: 1/1, `nhan_mat_sai`: 1/1, `su_kien_qua_ngan`: 1/1), không cờ nhầm bẫy đeo kính `cab_9002` hay khẩu trang `cab_9004`.
   - Chạy `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv`: sinh **13 cờ DMS** trên 7 clip (`cab_1001`–`cab_1005`, `cab_1007`, `cab_1008`).

3. **Mở video/frame & biểu đồ EAR/MAR kiểm tay bằng `src/xem.py`**:
   - Xuất ảnh và biểu đồ vào `ket-qua/issue/` (`xem_cab_1001_ear.png`, `xem_cab_1001_f255.png`, `xem_cab_1001_f315.png`, `xem_cab_1002_ear.png`, `xem_cab_1002_f180.png`, `xem_cab_1003_ear.png`, `xem_cab_1003_f160.png`, `xem_cab_1003_f250.png`, `xem_cab_1004_ear.png`, `xem_cab_1004_f100.png`, `xem_cab_1004_f302.png`, `xem_cab_1005_ear.png`, `xem_cab_1005_f143.png`, `xem_cab_1007_ear.png`, `xem_cab_1007_f191.png`, `xem_cab_1008_ear.png`, `xem_cab_1008_f150.png`).
   - Ghi nhận 10 dòng issue DMS đã xác nhận (`I-001` đến `I-010`) trong [ket-qua/issue_list.csv](file:///D:/K5-L23-Day23-XeBayTestna-Cabin-Data-QC/ket-qua/issue_list.csv).
   - Đối chứng mẫu hợp lệ không bị cờ nhầm: người đeo kính ở `cab_1003` (EAR mở trung vị ~0.210–0.218 không bị cờ nhầm ngoài đoạn lỗi landmark), `cab_1005` nói chuyện (`MAR <= 0.295`), các frame chuyển tiếp đầu/cuối ngáp ở `cab_1001`/`cab_1004` (<10 frame), và `cab_1007` đeo khẩu trang (`mouth=occluded`).

4. **Tự chấm Ô 5**:
   - Đã hoàn thiện `local/tu_cham_2A202603189.csv` theo mẫu `mau/tu_cham.csv` để nộp riêng trên LMS.

## Điều rút ra

- **Cùng một cờ `ear_vs_nhan`, nhưng cách sửa hoàn toàn khác nhau — bắt buộc phải mở frame video mới quyết định được**:
  - Ở `cab_1004` (đoạn `92-109`, [xem_cab_1004_f100.png](file:///D:/K5-L23-Day23-XeBayTestna-Cabin-Data-QC/ket-qua/issue/xem_cab_1004_f100.png)): mở frame 100 cho thấy **hai mắt nhắm thật** (trùng khớp với sự kiện `eyes_closed` 70–109 và EAR ~0.05 ở cả hai mắt). Đây là lỗi nhãn frame -> **sửa `eye=closed`** cho đoạn 92–109.
  - Ngược lại, ở `cab_1003` (đoạn `154-171`, [xem_cab_1003_f160.png](file:///D:/K5-L23-Day23-XeBayTestna-Cabin-Data-QC/ket-qua/issue/xem_cab_1003_f160.png)): mở frame 160 cho thấy **hai mắt đều đang mở rõ**, chỉ có bộ điểm Bài 3 của riêng `mattrai` (14–21) bị sập dẹt (`EAR=0.044`) trong khi `matphai` vẫn bình thường (`EAR=0.199`). Đây là lỗi điểm landmark -> **giữ nguyên `eye=open` và đặt lại điểm 14–21**.
- **Giới hạn quy tắc tự động**:
  - Ngưỡng EAR theo trung vị từng clip tránh được cờ nhầm toàn bộ clip người đeo kính (`cab_9002`, `cab_1003`), nhưng vẫn giả định đa số frame `eye=open` trong clip có landmark mắt đúng để trung vị không bị kéo lệch.
  - Ngưỡng `MAR > 0.50` liên tục `>= 10` frame phân biệt tốt giữa ngáp bỏ sót (`cab_1008` `124-175`, MAR tới 1.09) với nói chuyện bình thường (`cab_1005`, MAR <= 0.295) và 2–3 frame chuyển tiếp quanh cơn ngáp (`cab_1001`, `cab_1004`), nhưng vẫn cần mở frame xác nhận xem miệng mở kéo dài là ngáp thật hay nói/há miệng khác.
