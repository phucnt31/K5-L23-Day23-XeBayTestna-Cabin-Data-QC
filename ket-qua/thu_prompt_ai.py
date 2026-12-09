"""Thử quy tắc kiểm phiếu do AI viết (ket-qua/prompt_ai.md): 5 ca SAI phải ra 5 cờ, 5 ca ĐÚNG phải ra 0 cờ.
Chạy từ gốc repo:  python ket-qua/thu_prompt_ai.py
Dữ liệu thử là dòng giả (P001…, C001…), không phải dữ liệu lô."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import kiem_cabin as K

MUC = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

def kiem_phieu(manifest, phieu, flag, strip=True):
    """Code AI viết theo prompt. strip=False = bản đầu tiên (chưa .strip() consent_id)."""
    for r in manifest:
        if r["source"] != "real": continue
        f, pid, cid = r["file"], r["person_id"], (r["consent_id"].strip() if strip else r["consent_id"])
        if not cid: flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2", "thiếu consent_id"); continue
        p = phieu.get(cid)
        if p is None: flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2", cid); continue
        if p["person_id"] != pid: flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2", p["person_id"]); continue
        if p["trang_thai"] == "da_rut" or any(p[k] != "1" for k in MUC) or p["nguoi_tick"] != "nguoi_tham_gia":
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2", cid)

H = "consent_id,person_id,phien_ban,muc_dich,du_lieu,thoi_han,rut_lai,lien_he,don_vi,nguoi_tick,trang_thai,ngay_rut".split(",")
def P(c, p, tick="111111", ai="nguoi_tham_gia", tt="hieu_luc"):
    return dict(zip(H, [c, p, "v2", *tick, ai, tt, ""]))
PHIEU = {x["consent_id"]: x for x in [P("C001", "P001"), P("C002", "P002"), P("C003", "P003"),
         P("C004", "P004", tt="da_rut"), P("C005", "P005", ai="nhan_vien"), P("C006", "P006", tick="111011"), P("C007", "P007")]}
def M(f, p, src, c, gc=""): return dict(file=f, person_id=p, source=src, consent_id=c, ghi_chu=gc)
SAI = [M("t_s1.mp4", "P001", "real", ""),        # thieu_phieu
       M("t_s2.mp4", "P002", "real", "C999"),    # phieu_khong_ton_tai
       M("t_s3.mp4", "P003", "real", "C001"),    # phieu_sai_nguoi (C001 là của P001)
       M("t_s4.mp4", "P004", "real", "C004"),    # phieu_khong_hop_le: da_rut
       M("t_s5.mp4", "P006", "real", "C006")]    # phieu_khong_hop_le: rut_lai=0
DUNG = [M("t_d1.mp4", "P001", "real", "C001"),
        M("t_d2.mp4", "P007", "real", "C007 "),  # khoảng trắng thừa khi xuất Excel: vẫn là phiếu C007
        M("syn_t1.png", "SYN-0001", "synth", ""),
        M("syn_t2.png", "SYN-0002", "synth", "", gc="không có người thật"),
        M("t_d5.mp4", "P002", "real", "C002", gc="GPS tắt khi thu")]

def chay(fn, rows):
    out = []; fn(rows, PHIEU, lambda *a: out.append((a[1], a[3]))); return out
def todo1(rows, phieu, fl):
    K.FLAGS.clear(); K.todo1_hoso_phieu({"manifest": rows, "phieu": phieu})
    for x in K.FLAGS: fl(x["phan"], x["doi_tuong"], x["vi_tri"], x["quy_tac"])

for ten, fn in (("AI lần 1", lambda r, p, f: kiem_phieu(r, p, f, strip=False)),
                ("AI đã sửa", kiem_phieu), ("todo1 trong src", todo1)):
    s, d = chay(fn, SAI), chay(fn, DUNG)
    print(f"[{ten}] SAI {len(s)}/5 cờ {s}\n[{ten}] ĐÚNG {len(d)} cờ {d}")
