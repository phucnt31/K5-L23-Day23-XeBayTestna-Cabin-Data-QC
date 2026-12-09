# Nhờ trợ lý AI viết quy tắc kiểm phiếu đồng ý (TODO-1 · Ô 2)

Người lập: Nguyễn Khánh Trình (2A202603026) · Nhóm Xe bay testna · Lô CAB-B01
Tệp thử chạy lại được: `python ket-qua/thu_prompt_ai.py`

## Prompt đã gửi (đủ 4 phần)

> Viết một hàm Python `kiem_phieu(manifest, phieu, flag)` kiểm phiếu đồng ý cho lô dữ liệu cabin.
>
> **1. Dữ liệu vào**
> - `manifest`: list dict từ `hoso/manifest.csv`, cột `file, person_id, scenario, camera, light, source, consent_id, ghi_chu`. `source` là `real` hoặc `synth`. `consent_id` có thể trống.
> - `phieu`: dict `consent_id -> dòng` của `hoso/phieu_dong_y.csv`, cột `consent_id, person_id, phien_ban, muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi, nguoi_tick, trang_thai, ngay_rut`. Sáu ô tick là chuỗi `"1"`/`"0"`. `trang_thai` là `hieu_luc` hoặc `da_rut`.
> - `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)`: hàm ghi một dòng report.
>
> **2. Quy tắc (chép từ guideline Ô 2, không suy đoán thêm)**
> - Chỉ dòng `source=real` mới cần phiếu; synthetic không có người thật nên không cờ.
> - `consent_id` trống → `thieu_phieu`.
> - `consent_id` không có trong `phieu` → `phieu_khong_ton_tai`.
> - `phieu[consent_id].person_id` khác `person_id` của dòng → `phieu_sai_nguoi`.
> - Phiếu hợp lệ khi đủ 6 ô tick = `"1"` (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi), `nguoi_tick = nguoi_tham_gia` và `trang_thai` khác `da_rut`. Sai một điều kiện → `phieu_khong_hop_le`.
> - Mỗi dòng manifest tối đa một cờ, xét theo thứ tự trên.
>
> **3. Kết quả ra**: gọi `flag("hoso", <file>, "consent_id", <quy_tac>, "cao", "Ô 2", <chi_tiet>)`; dòng này vào `ket-qua/report_CAB-B01.csv` với cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`.
>
> **4. Ràng buộc**: chỉ thư viện chuẩn; dưới 15 dòng; không đọc ảnh/video; không sửa dữ liệu đầu vào.

Chỉ dán tên cột và dòng giả (P001, C001). Không dán ảnh, video hay dòng thật của lô.

## Code AI trả về (lần 1, 11 dòng)

```python
MUC = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
def kiem_phieu(manifest, phieu, flag):
    for r in manifest:
        if r["source"] != "real": continue
        f, pid, cid = r["file"], r["person_id"], r["consent_id"]
        if not cid: flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2", "thiếu consent_id"); continue
        p = phieu.get(cid)
        if p is None: flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", cid); continue
        if p["person_id"] != pid: flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2", p["person_id"]); continue
        if p["trang_thai"] == "da_rut" or any(p[k] != "1" for k in MUC) or p["nguoi_tick"] != "nguoi_tham_gia":
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", cid)
```

## Bộ thử

Phiếu giả: C001–C003 hợp lệ của P001–P003; C004 `da_rut`; C005 `nguoi_tick=nhan_vien`; C006 `rut_lai=0`; C007 hợp lệ của P007.

| # | Bộ | Dòng manifest (file, person_id, source, consent_id) | Kỳ vọng |
|---|---|---|---|
| S1 | SAI | t_s1.mp4, P001, real, *(trống)* | `thieu_phieu` |
| S2 | SAI | t_s2.mp4, P002, real, C999 | `phieu_khong_ton_tai` |
| S3 | SAI | t_s3.mp4, P003, real, C001 (phiếu của P001) | `phieu_sai_nguoi` |
| S4 | SAI | t_s4.mp4, P004, real, C004 (đã rút) | `phieu_khong_hop_le` |
| S5 | SAI | t_s5.mp4, P006, real, C006 (thiếu ô rut_lai) | `phieu_khong_hop_le` |
| D1 | ĐÚNG | t_d1.mp4, P001, real, C001 | 0 cờ |
| D2 | ĐÚNG | t_d2.mp4, P007, real, `"C007 "` (khoảng trắng thừa khi xuất Excel) | 0 cờ |
| D3 | ĐÚNG | syn_t1.png, SYN-0001, synth, *(trống)* | 0 cờ (synthetic không cần phiếu) |
| D4 | ĐÚNG | syn_t2.png, SYN-0002, synth, *(trống)*, ghi_chu "không có người thật" | 0 cờ |
| D5 | ĐÚNG | t_d5.mp4, P002, real, C002, ghi_chu "GPS tắt khi thu" | 0 cờ |

## Kết quả

| Phiên bản | Bộ SAI (cần 5) | Bộ ĐÚNG (cần 0) |
|---|---|---|
| AI lần 1 | 5/5 | **1 cờ nhầm**: D2 `phieu_khong_ton_tai` |
| AI đã sửa | 5/5 | 0 |
| `todo1_hoso_phieu` trong `src/kiem_cabin.py` | 5/5 | 0 |

**Chỗ phải sửa code AI:** bản lần 1 dùng `r["consent_id"]` nguyên văn, nên `"C007 "` không khớp khoá `C007` và bị báo "phiếu không tồn tại" dù phiếu có thật và hợp lệ. Đã sửa thành `r["consent_id"].strip()`. Bản trong `src/` đã có `.strip()` từ trước nên không phải đổi.

**Đối chiếu trên lô thật:** chạy `todo1_hoso_phieu` trên CAB-B01 ra 17 cờ. Mở `manifest.csv` và `phieu_dong_y.csv` kiểm từng dòng thì cả 17 đều là lỗi thật: 2 `thieu_phieu`, 1 `phieu_sai_nguoi`, 14 `phieu_khong_hop_le` từ 3 phiếu C021, C026, C045. Không cờ dòng synthetic nào (54 dòng), không cờ `cab_2019.mp4`. Chi tiết ở `ket-qua/issue_list.csv` I-016 đến I-032.

**Giới hạn:** quy tắc chỉ đọc bảng. Không phát hiện được phiếu giả chữ ký, phiếu ký sau ngày thu (bảng không có ngày ký), hay `nguoi_tick` ghi sai. Hai dòng `ghi_chu` "phiếu gửi sau" và "đã đồng ý miệng" vẫn cần người đọc để quyết định giữ hay loại clip.
