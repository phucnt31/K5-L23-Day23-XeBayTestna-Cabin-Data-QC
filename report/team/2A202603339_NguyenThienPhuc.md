# Báo cáo cá nhân · Day 23

- **MSSV:** `2A202603339`
- **Họ và tên:** Nguyễn Thiên Phúc
- **Tên nhóm:** Xe bay testna (`K5-L23` · Lead)

## Phần việc và bằng chứng

1. **Setup fork, phân công và tích hợp toàn bộ script QC ([`src/kiem_cabin.py`](../../src/kiem_cabin.py)):**
   - Khởi tạo fork public, phân công và vòng kiểm chéo trong [`TEAM.md`](../../TEAM.md), xử lý gộp nhánh sạch và chạy đối chứng [`src/cham_report.py`](../../src/cham_report.py) trên `luyen/CAB-L01` đạt **Precision 100,0%, Recall 100,0% (26/26 · 40/40 điểm)** phần bắt buộc và **Recall 100,0% (5/5)** phần điểm cộng; 8/8 unit tests trong [`tests/test_qc.py`](../../tests/test_qc.py) pass.
   - Chạy tái tạo [`ket-qua/report_CAB-B01.csv`](../../ket-qua/report_CAB-B01.csv) (71 cờ: 29 Hồ sơ, 23 DMS, 19 OMS; khớp tái tạo 100%, 0 dòng sai lệch).
2. **Triển khai phần Hồ sơ (TODO-1, TODO-2, Tuỳ chọn 1) trong [`src/kiem_cabin.py`](../../src/kiem_cabin.py):**
   - Sửa `hoso_danh_tinh_co_ban` (tách `danh_tinh_ten`, `danh_tinh_gps`, bỏ cờ nhầm bẫy `"GPS tắt"`).
   - Hoàn thiện `todo1_hoso_phieu` (gỡ `hoso_thieu_phieu_co_ban` trong `main()`, bỏ qua synthetic, kiểm đủ 6 ô tick, `nguoi_tick=nguoi_tham_gia`, `trang_thai=hieu_luc`) và `todo2_hoso_chia_tap_ma_tran` (`synth_trong_test`, `ro_ri_nguoi`, `o_thieu`).
   - Hoàn thiện `tuychon_danh_tinh_nang_cao`: bắt thêm tên thường nối chấm (`tran.thi.binh_dms03.mp4`), toạ độ không có chữ GPS (`cab_2078.mp4`), và biển số (`30A-512.34` ở `cab_2276.mp4`). Trên `CAB-L01` đạt 11/11 lỗi Hồ sơ, 0 cờ nhầm; trên `CAB-B01` bắt đủ 29 cờ Hồ sơ thật (`I-011`–`I-039`).
3. **Hỗ trợ hoàn thiện và xác nhận phần OMS (TODO-6, TODO-7, Tuỳ chọn 3):**
   - Cài đặt `todo6_bai2_mat_na` (`thieu_mat_na`, `mat_na_phu_tay` bằng `PIL.ImageDraw.polygon` + `numpy`, `mat_na_trung > 30%`), `todo7_bai4_pose` (`thieu_pose`, `pose_occ_out`, `pose_thieu_scope`, `pose_dao_lr` chỉ kiểm vai/hông), và `tuychon_oms_nang_cao` (`seat_theo_hong`, `belt_khong_can_cu`, `ghe_tre_lech`, `ghe_tre_khong_tre`).
   - Dùng `src/xem.py` xuất và mở kiểm trực tiếp **15 ảnh OMS mới** vào [`ket-qua/issue/`](../../ket-qua/issue/) (`xem_oms_10`…`xem_oms_39.png`), phủ **10/10 cờ OMS mức `cao`** và **9/9 cờ OMS `tb`/`thap`**, ghi nhận `I-051`–`I-065` và dọn sạch dòng trùng trong [`ket-qua/issue_list.csv`](../../ket-qua/issue_list.csv).
   - Mở kiểm tay **6 ảnh OMS ngoài cờ** (`oms_0001`, `oms_0007`, `oms_0014`, `oms_0022`, `oms_0029`, `oms_0034`) → 0 lỗi lọt, xác nhận 4 trường hợp biên hợp lệ.
4. **Tổng hợp Ô 4, quyết định lô và rà soát nộp bài:**
   - Hoàn thiện Ô 4 và quyết định **Rework** trong [`report/team/group_report.md`](./group_report.md) với số liệu khớp [`ket-qua/report_CAB-B01.csv`](../../ket-qua/report_CAB-B01.csv) và dẫn mã issue cụ thể; đối chiếu không sửa dữ liệu đầu vào `lo/`, `luyen/`.
   - Hoàn thiện Ô 5 tự chấm tại `local/tu_cham_2A202603339.csv` để nộp riêng lên LMS.

## Điều rút ra

- **Cờ `ghe_tre_khong_tre` minh hoạ rõ nguyên tắc "máy chỉ đặt câu hỏi, người mở ảnh mới quyết":** trên `CAB-B01`, quy tắc này sinh 5 cờ mức `thap` (`oms_0010`, `oms_0018`, `oms_0036`, `oms_0037`, `oms_0039`). Khi mở cả 5 ảnh bằng `src/xem.py`, **4 ảnh là ghế trẻ em trống hợp lệ** (`I-062`–`I-065`), nhưng riêng **`oms_0036` (`I-060`, [`xem_oms_36.png`](../../ket-qua/issue/xem_oms_36.png)) lại có một trẻ em ngồi rõ ràng trong ghế `#237` bị bỏ sót hoàn toàn nhãn `person` và pose**. Nếu xoá cờ hàng loạt vì nghĩ quy tắc hay báo nhầm thì sẽ bỏ lọt lỗi nghiêm trọng nhất của tập OMS; ngược lại nếu sửa hàng loạt không mở ảnh thì sẽ tạo ra 4 nhãn người ảo trên ghế trống.
- **Tương tác chéo giữa các quy tắc dễ tạo cờ nhầm nếu không xử lý điều kiện biên:** khi cài `todo6_bai2_mat_na`, nếu kiểm `thieu_mat_na` thuần tuý theo `(seat, belt=fastened)` sẽ cờ nhầm cả trường hợp ngực bị che kín (thực chất là lỗi `belt_khong_can_cu`, không phải thiếu mặt nạ) lẫn trường hợp `person` bị gán nhầm `seat` nhưng đã có mặt nạ dây nằm trong box (`seat_theo_hong`). Ngoài ra, với lỗi kiểm bảng Hồ sơ, lỗi khoảng trắng thừa (`"C007 "`) hay regex Unicode (`[A-ZÀ-Ỹ]` khớp nhầm chữ thường `đã đồng`) cho thấy mọi quy tắc tự động đều phải thử trên cả bộ ca sai lẫn ca hợp lệ đối chứng trước khi tin.
