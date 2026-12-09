# Báo cáo cá nhân · Day 23

- MSSV: 2A202603220
- Họ và tên: Trịnh Vinh Khánh
- Tên nhóm: Xe bay testna

## Phần việc và bằng chứng

Phần việc: TODO-5 (Bài 3, landmark 50) và Tuỳ chọn 4 (vị trí Bài 3), trong `src/kiem_cabin.py`.

- **TODO-5 (`todo5_bai3_cau_truc`):** kiểm trùng point_id, thiếu skeleton (mức nhóm và mức điểm lẻ), điểm vừa occluded vừa outside, và đảo trái/phải theo ảnh. Sửa để bỏ cờ nhầm: điểm thiếu lẻ không báo khi cả nhóm đã thiếu hoặc frame có điểm lặp. Bằng chứng: lô luyện, `cham_report` cho Bài 3 bắt buộc khớp 2/2 (CAB-L01-004 `dao_trai_phai`, CAB-L01-007 `trung_point_id`), precision bắt buộc 100%.
- **Tuỳ chọn 4 (`tuychon_bai3_vi_tri`):** `diem_ngoai_hop` (điểm nằm ngoài hộp mặt từ `frames.csv`, nới 5%) và `nhay_diem` (median dịch chuyển của nhóm điểm > 10% bề rộng mặt, bỏ qua khoảng đảo trái/phải). Bằng chứng: lô luyện khớp CAB-L01-011 và CAB-L01-002; điểm cộng khớp 2/2.
- **Lô chấm CAB-B01:** 6 cờ Bài 3, tái lập từ dữ liệu và khớp với báo cáo của nhóm: cab_1002 30–60 (`dao_trai_phai`), cab_1005 200–209 (`trung_point_id`), cab_1006 20–80 (`thieu_skeleton`, nhóm longmayphai), cab_1006 220–230 (`occ_va_out`), cab_1007 90 (`diem_ngoai_hop`), cab_1001 180–181 (`nhay_diem`).

## Điều rút ra

**Lỗi đảo trái/phải đã xác nhận: cab_1002 frame 30–60 (I-045).** Ở cả ba frame 30, 45, 60, nhãn xanh (trái ảnh) nằm bên phải ảnh và nhãn đỏ nằm bên trái, trong khi `head=front`. Lỗi là nhãn gán điểm, không phải tư thế khuôn mặt. Kết luận: lỗi thật, mã `dao_trai_phai`. Cách sửa đề xuất: hoán đổi nhãn trong đoạn 30–60, rồi chạy lại `dao_trai_phai` để kiểm tra. Cùng kiểu lỗi đã khớp với đáp án CAB-L01-004. Bằng chứng: `ket-qua/issue/xem_cab_1002_f30.png`, `xem_cab_1002_f45.png`, `xem_cab_1002_f60.png`.

**Cờ cần kiểm tay đã xác nhận: cab_1007 frame 90, điểm 11 (I-049).** Điểm 11 có toạ độ (852, 448), nằm ngoài khuôn mặt và cách xa các điểm 10, 12, 13. Ảnh f90 cho thấy điểm 11 vẽ đặc, trong khi điểm 12–13 vẽ rỗng (occluded). Frame 89 và 91 điểm 11 nằm đúng vị trí, nên đây là lỗi toạ độ đơn lẻ. Kết luận: lỗi thật, mã `diem_ngoai_hop`. Đề xuất đặt lại toạ độ theo frame 89 và 91, không sửa file gốc khi chưa có quyết định của nhóm. Bằng chứng: `ket-qua/issue/xem_cab_1007_f90.png`.

**Lỗi bỏ lọt đã xác nhận: cab_1001 frame 180, nhóm moingoai (I-050).** Nhóm điểm môi ngoài dịch khoảng 22% bề rộng mặt chỉ trong frame 180, rồi trở lại ở frame 181. Miệng vẫn `mouth=closed` ở cả ba frame 179–181, môi trong, mũi và mắt không đổi. Cử động thật không thể đổi rồi trở lại trong một frame, nên đây là lỗi điểm 1 frame. Kết luận: lỗi thật, mã `nhay_diem`. Đề xuất nội suy toạ độ frame 180 từ frame 179 và 181, ghi rõ phương pháp. Bằng chứng: `ket-qua/issue/xem_cab_1001_f179.png`, `xem_cab_1001_f180.png`, `xem_cab_1001_f181.png`.

**Hạn chế đã biết:**
- Ngưỡng 5% (`diem_ngoai_hop`) và 10% (`nhay_diem`) là lựa chọn của em, chưa đối chiếu với guideline. Kiểm tra độ nhạy cho thấy kết quả `diem_ngoai_hop` không đổi với ngưỡng 0%, 5%, 10%.
- Mã `thu_tu_doc` (mức thấp) chưa được cài đặt.
- I-047 (cab_1006 frame 20–80) và I-048 (cab_1006 frame 220–230) cần đối chiếu điều khoản Occluded và outside trong guideline trước khi chốt cách sửa.