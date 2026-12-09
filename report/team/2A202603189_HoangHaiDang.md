# Báo cáo cá nhân · Day 23

- MSSV: `2A202603189`
- Họ và tên: Hoàng Hải Đăng
- Tên nhóm: Xe bay testna (`K5-L23`)

## Phần việc và bằng chứng

- **Script QC DMS ([`src/kiem_cabin.py`](../../src/kiem_cabin.py))**:
  - `todo3_dms_su_kien_vs_frame`: đối chiếu hai chiều `events.csv` ↔ `frames.csv` (`su_kien_vs_frame`, `frame_thieu_su_kien`), bắt giá trị ngoài `GIA_TRI` (`gia_tri_khong_hop_le`) và sự kiện cùng loại chồng lấn (`chong_lan`).
  - `todo4_dms_ear`: tính EAR từng mắt (`ear_mat()`), lấy trung vị `eye=open` của chính clip làm chuẩn, cờ đoạn `>= 5` frame `eye=open` có `EAR < 45%` chuẩn (`ear_vs_nhan`).
  - `tuychon_dms_mar_kich_ban` (Tuỳ chọn 2): cờ đoạn `>= 10` frame `MAR > 0.50` nhưng `mouth != yawn` (`mar_vs_nhan`) và đối chiếu số sự kiện thực tế với `kich_ban.csv` (`lech_kich_ban`).
- **Kết quả chạy & kiểm tay**:
  - Lô luyện `luyen/CAB-L01` (qua `cham_report.py`): đạt **100.0% precision** phần bắt buộc, bắt đủ 100% lỗi DMS thuộc TODO-3 & TODO-4, không cờ nhầm bẫy đeo kính (`cab_9002`) hay khẩu trang (`cab_9004`).
  - Lô chấm `lo/CAB-B01` ([`ket-qua/report_CAB-B01.csv`](../../ket-qua/report_CAB-B01.csv)): sinh **13 cờ DMS** trên 7 clip (`cab_1001`–`cab_1005`, `cab_1007`, `cab_1008`).
  - Dùng `src/xem.py` xuất 17 ảnh/biểu đồ vào `ket-qua/issue/` và xác nhận **10 issue DMS** (`I-001`–`I-010`) trong [`ket-qua/issue_list.csv`](../../ket-qua/issue_list.csv); đồng thời kiểm mẫu hợp lệ không bị cờ nhầm (đeo kính `cab_1003`, nói chuyện `cab_1005` với `MAR <= 0.295`, khẩu trang `cab_1007`).
- **Tự chấm Ô 5**: đã hoàn thiện `local/tu_cham_2A202603189.csv` nộp riêng trên LMS.

## Điều rút ra

- **Cờ `ear_vs_nhan` bắt buộc phải mở frame để phân biệt lỗi nhãn hay lỗi landmark**:
  - [`cab_1004` (`92-109`)](../../ket-qua/issue/xem_cab_1004_f100.png): frame 100 cho thấy **hai mắt nhắm thật** (EAR ~0.05, trùng sự kiện `eyes_closed` 70–109) → **sửa nhãn `eye=closed`**.
  - [`cab_1003` (`154-171`)](../../ket-qua/issue/xem_cab_1003_f160.png): frame 160 cho thấy **hai mắt vẫn mở**, chỉ landmark `mattrai` (14–21) bị sập dẹt (`EAR=0.044`) trong khi `matphai` bình thường (`EAR=0.199`) → **giữ `eye=open`, đặt lại điểm 14–21**.
- **Giới hạn có thể bỏ lọt**: ngưỡng EAR theo trung vị clip giả định phần lớn frame `eye=open` có landmark đúng; ngưỡng `MAR > 0.50` (`>= 10` frame) lọc được chớp/chuyển tiếp ngắn nhưng vẫn cần mở ảnh để xác nhận ngáp thật (`cab_1008` `124-175`, MAR tới 1.09) với trường hợp há miệng khác.
