# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Thiên Phúc (2A202603339 — Lead, nhóm Xe bay testna)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì

Script `src/kiem_cabin.py` (đã hoàn thành đủ 7/7 TODO bắt buộc và 4/4 nhóm quy tắc tuỳ chọn; chấm đối chứng trên lô luyện `luyen/CAB-L01` đạt **Precision 100,0%, Recall 100,0% (26/26, 40/40 điểm)** ở phần bắt buộc và **Recall 100,0% (5/5)** ở phần điểm cộng) quét toàn bộ lô `lo/CAB-B01` và xuất `ket-qua/report_CAB-B01.csv`:

| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---:|---:|
| Hồ sơ (`manifest`, `phieu_dong_y`, `nguoi_tham_gia`, `chia_tap`, `muc_tieu`) | 354 dòng manifest (300 thật, 54 synthetic), 56 phiếu, 110 người, 15 ô ma trận | 29 | 26 |
| DMS (`frames`, `events`, `face_points`, `kich_ban`) | 8 clip / 2.880 frame (11 sự kiện, 144.000 điểm Bài 3) | 23 | 16 |
| OMS (`instances_default`, `pose_points`, `so_do_ghe`) | 40 ảnh / 264 nhãn COCO + 96 skeleton pose | 19 | 10 |
| **Tổng cộng** | **Toàn bộ lô CAB-B01** | **71** | **52** |

## 2. Người xem gì

- **Đã mở ảnh/video và đối chiếu bảng:** **toàn bộ 71/71 cờ** trên `ket-qua/report_CAB-B01.csv` (ghi thành **63 dòng issue có cờ** `I-001`–`I-042` và `I-045`–`I-065` trong `ket-qua/issue_list.csv` do một số lỗi cùng vị trí gộp 2–3 cờ như `I-004`, `I-006`, `I-008`, `I-009`, `I-045`, `I-050`, `I-058`, cộng thêm 2 dòng mẫu đối chứng không cờ `I-043`, `I-044` thành **65 dòng**). Cách chọn mẫu: mở kiểm **100% cờ OMS mức `cao` (10/10)**, toàn bộ **9/9 cờ OMS `tb`/`thap`**, toàn bộ **23/23 cờ DMS** bằng `src/xem.py` (lưu 34 ảnh/biểu đồ bằng chứng vào `ket-qua/issue/`), và đối chiếu trực tiếp toàn bộ **29/29 cờ Hồ sơ** trên các tệp CSV gốc.
- **Trong số đã mở (63 dòng có cờ / 71 cờ):** **59 lỗi thật (`loi_that`)**, **4 ca hợp lệ (`hop_le`)** (chính là 4 ghế trẻ em trống `I-062`–`I-065` do quy tắc mức `thap` `ghe_tre_khong_tre` cố ý sàng lọc cho người mở ảnh) → **precision ước lượng = `59/63 = 93,7%`** theo dòng issue (hoặc **`67/71 = 94,4%`** theo từng dòng cờ; riêng **52/52 cờ mức `cao` đạt 100,0% lỗi thật**).
- **Mẫu kiểm tay ngoài cờ (ảnh/clip/bảng KHÔNG bị cờ):** đã kiểm **12 mục** gồm:
  - **6 ảnh OMS không bị cờ** (`oms_0001`, `oms_0007`, `oms_0014`, `oms_0022`, `oms_0029`, `oms_0034`) → thấy **0 lỗi lọt (0/6)**; đồng thời xác nhận script không cờ nhầm 4 trường hợp biên hợp lệ: người lớn bế trẻ cùng ghế S3 (`oms_0007`), `child_seat` + trẻ cùng ghế S4 (`oms_0014`), mặt nạ dây chéo đã tách 2 đa giác chừa bàn tay (`oms_0022`), pose `< 6` điểm Visible đã ghi `UNCERTAIN_SCOPE` (`oms_0029`).
  - **4 clip/đoạn DMS không bị cờ** (`cab_1003` đeo kính ngoài đoạn lỗi landmark, `cab_1005` nói chuyện MAR ≤ 0,295, `cab_1007` đeo khẩu trang `mouth=occluded`, đoạn chuyển tiếp đầu/cuối ngáp ở `cab_1001`/`cab_1004`) → thấy **0 lỗi lọt (0/4)**.
  - **2 nhóm mẫu đối chứng Hồ sơ** (`cab_2019.mp4` ghi `"GPS tắt khi thu"` `I-043`, và 54 dòng synthetic trống `consent_id` `I-044`) → thấy **0 lỗi lọt (0/2)**.
  - → Tổng kiểm ngoài cờ: **12 mục, thấy 0 lỗi** → ước lượng lỗi lọt thấp trên các lỗi hình học/quy tắc cơ bản, nhưng cỡ mẫu nhỏ chưa loại trừ được lỗi thị giác tinh mà script không đọc được.

## 3. Rủi ro đã biết (nói thật phần còn lọt)

- **Loại lỗi script không thấy được:**
  - *OMS:* hộp `person`/`child_seat`/`item` vẽ lỏng hoặc cắt mất phần cơ thể; bỏ sót hoàn toàn `person`/`item` không nằm trong `child_seat`; nhầm `age=adult/child` ở ghế khác S1; mặt nạ `seatbelt` vẽ lệch khỏi dải dây thực tế nhưng vẫn khớp thuộc tính `seat`/`part`; điểm pose đặt lệch khớp nhẹ nhưng vẫn giữ đúng chiều L/R và số điểm Visible.
  - *DMS & Bài 3:* nhãn `head`/`gaze`/`mouth` sai nhưng vẫn thuộc `GIA_TRI` hợp lệ và không mâu thuẫn sự kiện/EAR/MAR (ví dụ nhầm `gaze=road` với `mirror`/`cluster`, hoặc `mouth=closed` với `talk`); landmark trôi chậm dần qua nhiều frame (`< 10%` bề rộng mặt mỗi bước); quy tắc `thu_tu_doc` (mức thấp) chưa cài; đoạn mắt nhắm sai nhãn ngắn hơn 5 frame.
  - *Hồ sơ:* script chỉ đọc bảng CSV nên không phát hiện được phiếu đồng ý ký sau ngày thu, chữ ký không hợp lệ, `nguoi_tick` bị nhập sai từ đầu, hay thông tin cá nhân lộ trong nội dung video/âm thanh không ghi ở `manifest.csv`.
- **Quy tắc còn báo nhầm nhiều (hoặc dễ nhiễu):**
  - `ghe_tre_khong_tre` (mức `thap`): báo **4 ca hợp lệ trên 5 cờ** (`I-062`–`I-065` là ghế trống thật, chỉ `I-060` ở `oms_0036` là sót nhãn trẻ thật → precision riêng 20%). Đây là giới hạn tất yếu của kiểm quy tắc trên JSON không nhìn pixel; cách xử lý đúng là giữ mức `thap` để người mở ảnh lọc, hoặc kết hợp thêm mô hình phát hiện người trong vùng `child_seat` ở phiên bản sau.
  - `ear_vs_nhan` và `mar_vs_nhan`: ngưỡng EAR theo trung vị clip giả định đa số frame `eye=open` có landmark chuẩn (nếu cả clip bị loá kính kéo dài thì trung vị bị kéo xuống); `mar_vs_nhan` có thể báo nhầm khi tài xế nói to/cười ≥ 10 frame. Luôn phải mở frame xác nhận xem cần sửa nhãn hay sửa điểm (như đối lập giữa `I-005` sửa điểm và `I-006` sửa nhãn).
  - `lech_kich_ban`: chỉ so tổng số sự kiện kỳ vọng theo kịch bản nên báo thêm 2 cờ phụ trên `CAB-L01` và dễ trùng nguyên nhân với `su_kien_vs_frame`/`frame_thieu_su_kien`; chỉ dùng làm tín hiệu đối chiếu cấp clip.

## 4. Quyết định lô: Release / Hold / Rework

- **Quyết định:** **Rework** *(tạm giữ lô, không Release; trả về xử lý pháp lý/PII, sửa chia tập và rework toàn bộ nhãn lỗi trước khi tái kiểm).*
- **Lý do (dẫn mã issue):**
  1. **Vi phạm pháp lý, quyền rút đồng ý và lộ danh tính (PII) — lỗi chặn tuyệt đối:** 5 lỗi lộ tên thật, toạ độ GPS và biển số xe trong tên tệp/ghi chú (`I-011`–`I-015`); 5 clip của `P021` đã rút đồng ý (`trang_thai=da_rut`) vẫn còn trong manifest (`I-019`–`I-023`); 2 clip thật thiếu `consent_id` (`I-016`, `I-017`), 1 clip gắn nhầm phiếu người khác (`I-018`), và 9 clip dùng 2 phiếu không hợp lệ do nhân viên tick hộ hoặc thiếu ô quyền rút lại (`I-024`–`I-032`).
  2. **Rò rỉ dữ liệu kiểm thử & thiếu độ phủ ma trận:** 3 ảnh synthetic lọt vào tập `test` (`I-033`–`I-035`), người `P002` bị rò rỉ ở cả `train` và `test` (`I-036`), và 3 ô ma trận đeo khẩu trang dưới mục tiêu 10 clip thật (`I-037` `khau_trang|nang_gat` = 0/10, `I-038` `khau_trang|dem_ir` = 7/10, `I-039` `khau_trang|ham` = 8/10).
  3. **Nhiều lỗi nhãn nặng ở DMS & Bài 3 (16 issue lỗi thật):** đảo `start/end` (`I-003`), sự kiện quá ngắn (`I-008`), chồng lấn (`I-009`), lệch/thiếu sự kiện (`I-001`, `I-002`, `I-004`), sai nhãn `eye`/`gaze`/`mouth` (`I-006`, `I-007`, `I-010`), điểm mắt sập dẹt (`I-005`), đảo trái/phải 31 frame (`I-045`), trùng `point_id` (`I-046`), thiếu hẳn skeleton `longmayphai` (`I-047`), vừa `occluded` vừa `outside` (`I-048`), điểm ngoài hộp (`I-049`) và nhảy điểm môi ngoài (`I-050`).
  4. **Nhiều lỗi nhãn nặng ở OMS Bài 1, 2, 4 (14 issue lỗi thật, gồm 10/10 cờ mức `cao`):** trùng ghế (`I-040`), gán nhầm tài xế thành trẻ (`I-041`), thiếu `belt` (`I-042`), thiếu mặt nạ dây chéo (`I-051`), hai mặt nạ `lap` trùng 92% (`I-052`), mặt nạ phủ cổ tay (`I-053`), pose đảo L/R toàn thân (`I-054`), `occluded+outside` (`I-055`), thiếu `UNCERTAIN_SCOPE` (`I-056`), thiếu hẳn pose (`I-057`), sai `seat` theo hông/ghế trẻ (`I-058`, `I-061`), đoán `belt=fastened` khi che kín ngực (`I-059`), và **bỏ sót hoàn toàn nhãn `person` + pose cho trẻ em đang ngồi trong ghế trẻ em** (`I-060`).
- **Việc phải xong trước khi gửi khách:**
  1. **Ô 2 (Pháp lý & PII):** Xoá vĩnh viễn 5 clip + nhãn của `P021` (`I-019`–`I-023`) kèm nhật ký xoá và thông báo team model; đổi tên tệp và xoá toạ độ/biển số cho `I-011`–`I-015`; sửa `consent_id` của `I-018` sau đối chiếu bản ký; tách tạm giữ/loại 11 clip phiếu thiếu hoặc không hợp lệ (`I-016`–`I-017`, `I-024`–`I-032`) cho tới khi bổ sung phiếu ký hợp lệ.
  2. **Ô 1 & Ô 3 (Chia tập & Độ phủ):** Chuyển `syn_0001.png`–`syn_0003.png` về `train` (`I-033`–`I-035`), chuyển `cab_2074.mp4` của `P002` sang `test` (`I-036`), tính lại ma trận phủ sau khi loại clip phiếu lỗi và thu bổ sung tối thiểu 15 clip thật đeo khẩu trang (`I-037`–`I-039`).
  3. **Rework nhãn DMS/OMS:** Sửa đủ 16 issue DMS/Bài 3 (`I-001`–`I-010`, `I-045`–`I-050`) và 14 issue OMS (`I-040`–`I-042`, `I-051`–`I-061`), ưu tiên cao nhất là bổ sung nhãn trẻ em ở `oms_0036` (`I-060`).
  4. **Tái kiểm cổng cuối:** Chạy lại `python src/kiem_cabin.py lo/CAB-B01` xác nhận **0 cờ mức `cao`**, review lại 100% các mục vừa sửa rồi mới xét **Release**.
