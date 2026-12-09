# Báo cáo cá nhân · Day 23

- MSSV: 2A202603026
- Họ và tên: Nguyễn Khánh Trình
- Tên nhóm: Xe bay testna

## Phần việc và bằng chứng

- Kiểm tay 29 cờ hồ sơ của report CAB-B01 (manifest, phiếu đồng ý, chia tập, ma trận): cả 29 là lỗi thật, không thấy lỗi lọt.
- Gộp `ket-qua/issue_list.csv`: 44 dòng (10 DMS của Đăng, 29 hồ sơ, 3 OMS mức cao, 2 mẫu hợp lệ). Ảnh OMS ở `ket-qua/issue/`.
- Viết `ket-qua/prompt_ai.md`: quy tắc kiểm phiếu. Bộ 5 ca sai ra 5 cờ; bộ 5 ca đúng ra 1 cờ nhầm do khoảng trắng, sửa bằng `.strip()` thì còn 0.

## Điều rút ra

Cờ `ro_ri_nguoi` P002 đúng, nhưng chỉ cần chuyển 1 clip (`cab_2074.mp4`) sang test vì 5/6 clip đã ở test. Sửa hàng loạt theo cờ sẽ chuyển sai 5 clip. Báo cáo là câu hỏi: phải mở bảng rồi mới quyết.
