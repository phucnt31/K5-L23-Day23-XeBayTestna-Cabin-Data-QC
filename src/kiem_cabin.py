"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict
import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
TEN_CO_BAN = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
GPS_CO_BAN = re.compile(r"\bgps\b[^0-9-]{0,10}-?\d{1,2}\.\d+", re.I)

def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py (đã bỏ bẫy 'GPS tắt' không có toạ độ)."""
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            val = r[cot]
            if not val:
                continue
            if TEN_CO_BAN.search(val):
                flag("hoso", r["file"], cot, "danh_tinh_ten", "cao", "Ô 2", f"nghi tên thật trong {cot}: {val}")
            if GPS_CO_BAN.search(val):
                flag("hoso", r["file"], cot, "danh_tinh_gps", "cao", "Ô 2", f"toạ độ GPS trong {cot}: {val}")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
MUC_PHIEU = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")

def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        f, pid, cid = r["file"], r["person_id"], r["consent_id"].strip()
        if not cid:
            flag("hoso", f, "consent_id", "thieu_phieu", "cao", "Ô 2", f"clip thật ({pid}) thiếu consent_id")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", f, "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"consent_id {cid} không tồn tại trong phieu_dong_y.csv")
            continue
        if p["person_id"] != pid:
            flag("hoso", f, "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} của {p['person_id']}, không khớp {pid}")
            continue
        ly_do = []
        if p["trang_thai"] == "da_rut" or p["trang_thai"] != "hieu_luc":
            ly_do.append(f"trạng thái={p['trang_thai']}")
        thieu_muc = [k for k in MUC_PHIEU if p.get(k) != "1"]
        if thieu_muc:
            ly_do.append("thiếu tick " + ",".join(thieu_muc))
        if p.get("nguoi_tick") != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p.get('nguoi_tick')}")
        if ly_do:
            flag("hoso", f, "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid} ({pid}): " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_cua_nguoi = defaultdict(set)
    dem_o = Counter()
    for r in L["manifest"]:
        f, pid, src = r["file"], r["person_id"], r["source"]
        sp = L["chia_tap"].get(f, "")
        if src != "real" and sp == "test":
            flag("hoso", f, "split", "synth_trong_test", "cao", "Ô 3", f"dữ liệu {src} nằm trong tập test")
        if pid and sp:
            tap_cua_nguoi[pid].add(sp)
        if src == "real":
            nguoi = L["nguoi"].get(pid)
            if nguoi:
                dem_o[(nguoi["phu_kien"], r["light"])] += 1
    for pid, sps in sorted(tap_cua_nguoi.items()):
        if {"train", "test"} <= sps or len(sps) > 1:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} xuất hiện ở nhiều tập: {','.join(sorted(sps))}")
    mt = L["muc_tieu"]
    muc_tieu = mt["muc_tieu_moi_o"]
    for pk in mt["hang"]:
        for lt in mt["cot"]:
            n = dem_o[(pk, lt)]
            if n < muc_tieu:
                flag("hoso", "ma_tran", f"{pk}|{lt}", "o_thieu", "tb", "Ô 1",
                     f"{pk} x {lt}: {n} clip thật < mục tiêu {muc_tieu}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    for clip in sorted(set(L["frames"]) | set(L["events"])):
        frs = L["frames"].get(clip, [])
        evs = L["events"].get(clip, [])
        by_frame = {int(r["frame"]): r for r in frs}

        # a) Sự kiện -> nhãn từng frame
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s or t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            sub = [by_frame[f] for f in range(s, t + 1) if f in by_frame]
            if not sub:
                continue
            if ten == "eyes_closed":
                open_fs = [int(r["frame"]) for r in sub if r["eye"] == "open"]
                for a, b in gop_frame(open_fs):
                    flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: sự kiện eyes_closed ({s}-{t}) có {b-a+1} frame eye=open")
            elif ten == "yawn":
                n_ok = sum(1 for r in sub if r["mouth"] == "yawn")
                if n_ok * 2 < len(sub):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: sự kiện yawn chỉ có {n_ok}/{len(sub)} frame mouth=yawn")
            elif ten == "phone":
                n_ok = sum(1 for r in sub if r["gaze"] == "phone")
                if n_ok * 2 < len(sub):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: sự kiện phone chỉ có {n_ok}/{len(sub)} frame gaze=phone")

        # b) Nhãn frame liên tục -> thiếu sự kiện
        for ten, col, val in (("eyes_closed", "eye", "closed"),
                              ("yawn", "mouth", "yawn"),
                              ("phone", "gaze", "phone")):
            min_len = SO_FRAME_TOI_THIEU[ten]
            same_evs = [sorted((int(e["start"]), int(e["end"]))) for e in evs if e["event"] == ten]
            for i0, i1 in runs([r[col] == val for r in frs]):
                f0, f1 = int(frs[i0]["frame"]), int(frs[i1]["frame"])
                run_len = f1 - f0 + 1
                if run_len < min_len:
                    continue
                covered = sum(1 for f in range(f0, f1 + 1) if any(es <= f <= et for es, et in same_evs))
                if covered * 2 < run_len:
                    flag("dms", clip, f"{f0}-{f1}", "frame_thieu_su_kien", "cao", "DMS",
                         f"đoạn {col}={val} ({run_len} frame) chỉ được sự kiện {ten} phủ {covered}/{run_len}")

        # c) Nhãn frame ngoài GIA_TRI
        for col, valid in GIA_TRI.items():
            bad_fs = [int(r["frame"]) for r in frs if r[col] not in valid]
            for a, b in gop_frame(bad_fs):
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"cột {col} có giá trị ngoài tập hợp lệ")

        # d) Hai sự kiện cùng loại chồng lấn
        by_type = defaultdict(list)
        for e in evs:
            s, t = sorted((int(e["start"]), int(e["end"])))
            by_type[e["event"]].append((s, t, e["row"]))
        for ten, spans in by_type.items():
            spans.sort()
            prev_s, prev_t, prev_row = spans[0]
            for s, t, row in spans[1:]:
                if s <= prev_t:
                    ov_s, ov_t = s, min(prev_t, t)
                    flag("dms", clip, f"{ov_s}-{ov_t}", "chong_lan", "cao", "DMS",
                         f"hai sự kiện {ten} chồng lấn: dòng {prev_row} ({prev_s}-{prev_t}) và dòng {row} ({s}-{t})")
                if t > prev_t:
                    prev_s, prev_t, prev_row = s, t, row

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frs in sorted(L["frames"].items()):
        diem_list = [diem_dung_duoc(L, clip, int(r["frame"])) for r in frs]
        hits_by_span = defaultdict(list)
        for mat in ("mattrai", "matphai"):
            ears = [ear_mat(d, mat) for d in diem_list]
            open_ears = [v for r, v in zip(frs, ears) if r["eye"] == "open" and v is not None]
            if not open_ears:
                continue
            med = statistics.median(open_ears)
            thr = 0.45 * med
            for i0, i1 in runs([r["eye"] == "open" and v is not None and v < thr for r, v in zip(frs, ears)]):
                f0, f1 = int(frs[i0]["frame"]), int(frs[i1]["frame"])
                if f1 - f0 + 1 >= 5:
                    mean_ear = sum(ears[i] for i in range(i0, i1 + 1)) / (i1 - i0 + 1)
                    hits_by_span[(f0, f1)].append(f"{mat} (tb={mean_ear:.3f} < 45%×{med:.3f}={thr:.3f})")
        for (f0, f1), details in sorted(hits_by_span.items()):
            flag("dms", clip, f"{f0}-{f1}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                 f"eye=open nhưng EAR thấp {f1-f0+1} frame: " + "; ".join(details))

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong cùng frame;
    - skeleton thiếu hẳn (mọi điểm của một nhóm trong SKELETON đều không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    loi = defaultdict(list)      # (clip, rule, extra) -> list frame
    for (clip, frame), rows in L["diem"].items():
        ids = Counter(int(p["point_id"]) for p in rows)

        # Point ID lặp
        for pid, n in ids.items():
            if n > 1:
                loi[(clip, "trung_point_id", str(pid))].append(frame)

        # Skeleton thiếu hẳn (mức nhóm)
        nhom_thieu = {ten for ten, pts in SKELETON.items() if not any(p in ids for p in pts)}
        for ten in sorted(nhom_thieu):
            loi[(clip, "thieu_skeleton", ten)].append(frame)

        # Điểm thiếu lẻ (mức điểm): bỏ qua nếu cả nhóm đã thiếu, hoặc frame có điểm lặp
        co_trung = any(n > 1 for n in ids.values())
        for pid in range(50):
            if pid in ids:
                continue
            if any(pid in SKELETON[ten] for ten in nhom_thieu):
                continue  # đã báo ở mức nhóm
            if co_trung:
                continue  # cùng lỗi với trung_point_id
            loi[(clip, "thieu_skeleton", str(pid))].append(frame)

        # Occluded và outside cùng lúc
        for p in rows:
            if p["occluded"] == "1" and p["outside"] == "1":
                loi[(clip, "occ_va_out", p["point_id"])].append(frame)

        # Trái/phải theo ảnh
        toa_do = diem_dung_duoc(L, clip, frame)
        for ten, (trai, phai) in {
            "mat": (range(14, 22), range(22, 30)),
            "long_may": (range(0, 5), range(5, 10)),
        }.items():
            xt = [toa_do[i][0] for i in trai if i in toa_do]
            xp = [toa_do[i][0] for i in phai if i in toa_do]
            if xt and xp and sum(xt) / len(xt) >= sum(xp) / len(xp):
                loi[(clip, "dao_trai_phai", ten)].append(frame)

    mo_ta = {
        "trung_point_id": "point_id {} xuất hiện nhiều hơn 1 dòng trong cùng frame",
        "thieu_skeleton": "{} không có dòng nào trong frame",
        "occ_va_out": "điểm {} vừa occluded=1 vừa outside=1",
        "dao_trai_phai": "{}: x trung bình bên trái ảnh không nhỏ hơn bên phải",
    }
    for (clip, rule, extra), frs in sorted(loi.items()):
        for a, b in gop_frame(frs):
            flag("dms", clip, f"{a}-{b}", rule, "cao", "Bài 3", mo_ta[rule].format(extra))

def _ve_mat_na(seg, w, h):
    """Vẽ polygon COCO segmentation ra mảng numpy bool (h, w)."""
    im = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(im)
    for poly in seg or []:
        if len(poly) >= 6:
            dr.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)], fill=1)
    return np.asarray(im, dtype=bool)

def _pose_visible(pt):
    return pt is not None and pt["x"] != "" and pt["occluded"] == "0" and pt["outside"] == "0"

def _tam_trong_bbox(b_inner, b_outer):
    cx, cy = b_inner[0] + b_inner[2] / 2, b_inner[1] + b_inner[3] / 2
    return b_outer[0] <= cx <= b_outer[0] + b_outer[2] and b_outer[1] <= cy <= b_outer[1] + b_outer[3]

def _ti_le_giao_bbox(b1, b2):
    x1 = max(b1[0], b2[0]); y1 = max(b1[1], b2[1])
    x2 = min(b1[0] + b1[2], b2[0] + b2[2]); y2 = min(b1[1] + b1[3], b2[1] + b2[3])
    if x2 <= x1 or y2 <= y1:
        return 0.0
    inter = (x2 - x1) * (y2 - y1)
    mn = min(b1[2] * b1[3], b2[2] * b2[3])
    return inter / mn if mn > 0 else 0.0

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (im["width"], im["height"]) for im in L["coco"]["images"]}
    for img, anns in sorted(L["anh"].items()):
        w, h = kich_thuoc[img]
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        diags = [b for b in belts if b.get("attributes", {}).get("part") == "diagonal"]
        diag_seats = {b.get("attributes", {}).get("seat") for b in diags if b.get("attributes", {}).get("seat")}

        # a) person belt=fastened mà ghế không có mặt nạ diagonal
        for p in persons:
            at = p.get("attributes", {})
            if at.get("belt") != "fastened":
                continue
            pose = L["pose"].get(p["id"], {})
            # Nếu cả hai vai (6, 7) đều không Visible -> ngực bị che (xử lý ở belt_khong_can_cu)
            if pose and not _pose_visible(pose.get(6)) and not _pose_visible(pose.get(7)):
                continue
            seat = at.get("seat")
            co_diag = (seat in diag_seats) or any(_tam_trong_bbox(b["bbox"], p["bbox"]) for b in diags)
            if not co_diag:
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"person #{p['id']} ({seat}) belt=fastened nhưng thiếu mặt nạ diagonal")

        # Vẽ mặt nạ nhị phân cho tất cả seatbelt trong ảnh
        masks = [(b, _ve_mat_na(b.get("segmentation"), w, h)) for b in belts]

        # b) cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo
        for b, m in masks:
            if b.get("attributes", {}).get("part") != "diagonal":
                continue
            for p in persons:
                pose = L["pose"].get(p["id"], {})
                for pt_id in (10, 11):
                    pt = pose.get(pt_id)
                    if not _pose_visible(pt):
                        continue
                    ix, iy = int(round(float(pt["x"]))), int(round(float(pt["y"])))
                    if 0 <= ix < w and 0 <= iy < h and m[iy, ix]:
                        flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                             f"mặt nạ diagonal #{b['id']} phủ cổ tay pose {pt_id} ({ix},{iy}) của person #{p['id']}")
                        break

        # c) hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn
        for i in range(len(masks)):
            b1, m1 = masks[i]
            a1 = int(m1.sum())
            if a1 == 0:
                continue
            for j in range(i + 1, len(masks)):
                b2, m2 = masks[j]
                a2 = int(m2.sum())
                mn = min(a1, a2)
                if mn == 0:
                    continue
                inter = int((m1 & m2).sum())
                if inter / mn > 0.30:
                    flag("oms", img, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ #{b1['id']} và #{b2['id']} trùng {inter/mn:.0%} (>30%)")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in sorted(L["anh"].items()):
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            pid = a["id"]
            pose = L["pose"].get(pid)
            if not pose:
                flag("oms", img, f"ann={pid}", "thieu_pose", "cao", "Bài 4",
                     f"person #{pid} không có skeleton pose nào")
                continue

            # a) vừa occluded=1 vừa outside=1
            occ_out = sorted(pt for pt, r in pose.items() if r["occluded"] == "1" and r["outside"] == "1")
            if occ_out:
                flag("oms", img, f"ann={pid}", "pose_occ_out", "cao", "Bài 4",
                     f"person #{pid} có điểm vừa occluded vừa outside: {occ_out}")

            # b) dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5)
            vis_pts = [pt for pt, r in pose.items() if _pose_visible(r)]
            con_moc_dau = any(pt in pose and pose[pt]["x"] != "" and pose[pt]["outside"] == "0" for pt in MOC_DAU)
            scopes = {r.get("scope", "").strip() for r in pose.values() if r.get("scope", "").strip()}
            if len(vis_pts) < NGUONG_POSE_VISIBLE and con_moc_dau and "UNCERTAIN_SCOPE" not in scopes:
                flag("oms", img, f"ann={pid}", "pose_thieu_scope", "cao", "Bài 4",
                     f"person #{pid} chỉ có {len(vis_pts)} điểm Visible (<{NGUONG_POSE_VISIBLE}), còn mốc đầu nhưng thiếu UNCERTAIN_SCOPE")

            # c) L/R theo ảnh: chỉ kiểm vai (7 < 6) và hông (13 < 12), không kiểm cổ tay
            dao = []
            for r_id, l_id, ten_cap in ((6, 7, "vai"), (12, 13, "hông")):
                pr, pl = pose.get(r_id), pose.get(l_id)
                if (pr and pl and pr["x"] != "" and pl["x"] != ""
                        and pr["outside"] == "0" and pl["outside"] == "0"):
                    if float(pl["x"]) > float(pr["x"]):
                        dao.append(f"{ten_cap} x({l_id})={float(pl['x']):.1f} > x({r_id})={float(pr['x']):.1f}")
            if dao:
                flag("oms", img, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                     f"person #{pid} đảo L/R theo ảnh: " + "; ".join(dao))

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
HO_VN = (r"(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly|"
         r"truong|dinh|trinh|doan|mai|cao|ta|luong|thai|chu|ha|quach|to|ton|lam|phung|vuong|dao|kieu)")
TEN_NANG_CAO = re.compile(rf"(?<![a-zA-Z0-9]){HO_VN}[._-][a-z]{{2,}}(?:[._-][a-z]+)*(?![a-zA-Z0-9])", re.I)
TOA_DO = re.compile(r"(?<!\d)-?\d{1,2}\.\d{3,}\s*[NSns]?\s*[,;\s]\s*(?:lon\s*[=:]\s*)?-?\d{1,3}\.\d{3,}\s*[EWew]?(?!\d)")
BIEN_SO = re.compile(r"(?<![A-Za-z0-9])\d{2}[A-Z][A-Z0-9]?[-_\s]\d{3}\.\d{2}(?![A-Za-z0-9])"
                     r"|(?<![A-Za-z0-9])\d{2}[A-Z][A-Z0-9]?-\d{4,5}(?![A-Za-z0-9])", re.I)

def _tim_ten_titlecase(text):
    """Tìm cụm >= 2 từ viết hoa chữ cái đầu liên tiếp (ví dụ 'Nguyễn Văn An')."""
    tu = re.findall(r"[^\W\d_]+", text, flags=re.UNICODE)
    chuoi = []
    for w in tu:
        if len(w) >= 2 and w[0].isupper() and w[1:].islower():
            chuoi.append(w)
            if len(chuoi) >= 2:
                return " ".join(chuoi)
        else:
            chuoi = []
    return None

def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    for r in L["manifest"]:
        for cot in ("file", "ghi_chu"):
            val = r[cot]
            if not val:
                continue
            text = os.path.splitext(val)[0] if cot == "file" else val
            if not TEN_CO_BAN.search(val):
                m_ten = TEN_NANG_CAO.search(text)
                ten_hit = m_ten.group(0).strip() if m_ten else (_tim_ten_titlecase(text) if cot == "ghi_chu" else None)
                if ten_hit:
                    flag("hoso", r["file"], cot, "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                         f"nghi tên thật trong {cot}: {ten_hit}")
            if not GPS_CO_BAN.search(val):
                m_gps = TOA_DO.search(val)
                if m_gps:
                    flag("hoso", r["file"], cot, "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                         f"toạ độ trong {cot}: {m_gps.group(0).strip()}")
            m_bs = BIEN_SO.search(text)
            if m_bs:
                flag("hoso", r["file"], cot, "danh_tinh_bien_so", "cao", "Ô 2",
                     f"biển số trong {cot}: {m_bs.group(0).strip()}")

MAR_NGUONG = 0.50

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống).
    """
    manifest_clip = {os.path.splitext(r["file"])[0]: r for r in L["manifest"]
                     if r["file"].endswith(".mp4")}
    for clip in sorted(set(L["frames"]) | set(L["events"])):
        frs = L["frames"].get(clip, [])
        mars = [mar(diem_dung_duoc(L, clip, int(r["frame"]))) for r in frs]
        for i0, i1 in runs([r["mouth"] != "yawn" and v is not None and v > MAR_NGUONG for r, v in zip(frs, mars)]):
            f0, f1 = int(frs[i0]["frame"]), int(frs[i1]["frame"])
            if f1 - f0 + 1 >= 10:
                max_mar = max(mars[i] for i in range(i0, i1 + 1))
                mouths = sorted({frs[i]["mouth"] for i in range(i0, i1 + 1)})
                flag("dms", clip, f"{f0}-{f1}", "mar_vs_nhan", "tb", "Tuỳ chọn 2",
                     f"MAR > {MAR_NGUONG:.2f} (max={max_mar:.2f}) trong {f1-f0+1} frame nhưng mouth={','.join(mouths)}")

        m = manifest_clip.get(clip)
        if not m:
            continue
        kb = L["kich_ban"].get(m["scenario"])
        if not kb:
            continue
        exp_str = kb["su_kien_ky_vong"].strip()
        expected = {}
        if exp_str and exp_str != "-":
            for part in exp_str.split(";"):
                k, v = part.split("=")
                expected[k.strip()] = int(v.strip())
        actual = dict(Counter(e["event"] for e in L["events"].get(clip, [])))
        if expected != actual:
            flag("dms", clip, "", "lech_kich_ban", "tb", "Tuỳ chọn 2",
                 f"kịch bản {m['scenario']} kỳ vọng {expected or 'không sự kiện'}, thực tế {actual or 'không sự kiện'}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh).
    """
    ten = L["ten_lop"]
    vung_ghe = L["vung_ghe"]
    for img, anns in sorted(L["anh"].items()):
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        child_seats = [a for a in anns if ten[a["category_id"]] == "child_seat"]
        diags = [a for a in anns if ten[a["category_id"]] == "seatbelt"
                 and a.get("attributes", {}).get("part") == "diagonal"]

        # Xác định các person thuộc nhóm trùng ghế (để không lặp báo seat_theo_hong nếu cần)
        ghe_dem = defaultdict(list)
        for p in persons:
            s = p.get("attributes", {}).get("seat")
            if s:
                ghe_dem[s].append(p)
        trung_ghe_ids = set()
        for s, ps in ghe_dem.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                trung_ghe_ids.update(p["id"] for p in ps)

        for p in persons:
            at = p.get("attributes", {})
            pid = p["id"]
            seat = at.get("seat")
            pose = L["pose"].get(pid, {})

            # a) seat theo hông (trung điểm pose 12-13)
            p12, p13 = pose.get(12), pose.get(13)
            if (seat and pid not in trung_ghe_ids and p12 and p13
                    and p12["x"] != "" and p13["x"] != ""
                    and p12["outside"] == "0" and p13["outside"] == "0"):
                mx = (float(p12["x"]) + float(p13["x"])) / 2
                my = (float(p12["y"]) + float(p13["y"])) / 2
                ghe_hong = next((g for g, (x1, y1, x2, y2) in vung_ghe.items()
                                 if x1 <= mx <= x2 and y1 <= my <= y2), None)
                if ghe_hong and ghe_hong != seat:
                    flag("oms", img, f"ann={pid}", "seat_theo_hong", "tb", "Bài 1 × Bài 4",
                         f"person #{pid} gán seat={seat} nhưng trung điểm hông ({mx:.0f},{my:.0f}) nằm ở {ghe_hong}")

            # b) belt=fastened mà hai vai (6, 7) không Visible
            if at.get("belt") == "fastened" and pose:
                if not _pose_visible(pose.get(6)) and not _pose_visible(pose.get(7)):
                    co_diag = any(b.get("attributes", {}).get("seat") == seat or _tam_trong_bbox(b["bbox"], p["bbox"])
                                  for b in diags)
                    if not co_diag:
                        flag("oms", img, f"ann={pid}", "belt_khong_can_cu", "tb", "Bài 1",
                             f"person #{pid} ({seat}) belt=fastened nhưng cả hai vai (6,7) không Visible và không thấy dây")

        # c) person nằm trong box child_seat nhưng khác seat & d) child_seat không có trẻ
        for cs in child_seats:
            cs_seat = cs.get("attributes", {}).get("seat")
            co_tre = False
            for p in persons:
                at = p.get("attributes", {})
                p_seat = at.get("seat")
                ov = _ti_le_giao_bbox(p["bbox"], cs["bbox"])
                if ov > 0.5 and p_seat and cs_seat and p_seat != cs_seat:
                    flag("oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1",
                         f"person #{p['id']} ({p_seat}) nằm trong box child_seat #{cs['id']} ({cs_seat})")
                if at.get("age") == "child" and (p_seat == cs_seat or ov > 0.3):
                    co_tre = True
            if not co_tre:
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat #{cs['id']} ({cs_seat}) không có nhãn person trẻ — mở ảnh kiểm ghế trống hay thiếu nhãn")


def tuychon_bai3_vi_tri(L):
    """(+) Skeleton nhảy > 10% bề rộng mặt giữa hai frame liền nhau.
    Bề rộng mặt đo bằng khoảng x của các điểm dùng được trong frame đó.
    """
    MARGIN = 0.05
    NGUONG = 0.10
    NHOM = {"mattrai": range(14, 22), "matphai": range(22, 30), "moingoai": range(30, 42),
            "moitrong": range(42, 50), "songmui": range(10, 14),
            "longmaytrai": range(0, 5), "longmayphai": range(5, 10)}

    # a) Điểm ngoài hộp mặt
    ngoai = defaultdict(list)            # (clip, point_id) -> list frame
    for clip, rows in L["frames"].items():
        for r in rows:
            f = int(r["frame"])
            x1, y1, x2, y2 = (float(r[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
            w, h = x2 - x1, y2 - y1
            for i, (x, y) in diem_dung_duoc(L, clip, f).items():
                if (x < x1 - MARGIN * w or x > x2 + MARGIN * w or
                        y < y1 - MARGIN * h or y > y2 + MARGIN * h):
                    ngoai[(clip, i)].append(f)
    for (clip, i), frs in sorted(ngoai.items()):
        for a, b in gop_frame(frs):
            flag("dms", clip, f"{a}-{b}", "diem_ngoai_hop", "tb", "Vị trí Bài 3",
                 f"điểm {i} nằm ngoài hộp mặt (nới {MARGIN:.0%})")

    # b) Nhảy theo nhóm
    def _dao(p):
        t = [p[i][0] for i in range(14, 22) if i in p]
        ph = [p[i][0] for i in range(22, 30) if i in p]
        return bool(t and ph and sum(t) / len(t) >= sum(ph) / len(ph))

    theo_clip = defaultdict(set)
    for clip, frame in L["diem"]:
        theo_clip[clip].add(frame)
    for clip, frs in sorted(theo_clip.items()):
        for f in sorted(frs):
            truoc = diem_dung_duoc(L, clip, f - 1)
            nay = diem_dung_duoc(L, clip, f)
            if not truoc or not nay or _dao(truoc) != _dao(nay):
                continue
            xs = [v[0] for v in truoc.values()]
            bo_rong = max(xs) - min(xs)
            if bo_rong <= 0:
                continue
            nhom_nhay = []
            for ten, ids in NHOM.items():
                ds = [math.dist(nay[i], truoc[i]) for i in ids if i in nay and i in truoc]
                if ds and statistics.median(ds) > NGUONG * bo_rong:
                    nhom_nhay.append(ten)
            if nhom_nhay:
                flag("dms", clip, str(f), "nhay_diem", "tb", "Vị trí Bài 3",
                     f"nhóm {', '.join(nhom_nhay)} dịch chuyển giữa frame {f-1} và {f}")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
