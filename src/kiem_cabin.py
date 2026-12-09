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
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Bắt dạng Ho_Ten và GPS có toạ độ.
    'GPS tắt' không có toạ độ nên không tính là lộ vị trí."""
    ten = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    toa_do = re.compile(r"\d{1,3}\.\d{3,}")
    for r in L["manifest"]:
        text = r["file"] + " " + r["ghi_chu"]
        if ten.search(text) or (re.search(r"GPS|gps", text) and toa_do.search(text)):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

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
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    o_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"]
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2",
                 "clip thật thiếu consent_id")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"{cid} không có trong phieu_dong_y.csv")
            continue
        if p.get("person_id") != r["person_id"]:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"{cid} thuộc {p.get('person_id')} nhưng clip là {r['person_id']}")
            continue
        ly_do = []
        thieu = [k for k in o_tick if p.get(k) != "1"]
        if thieu:
            ly_do.append("thiếu tick " + ",".join(thieu))
        if p.get("nguoi_tick") != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p.get('nguoi_tick')}")
        if p.get("trang_thai") != "hieu_luc":
            ly_do.append(f"trang_thai={p.get('trang_thai')}")
        if ly_do:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"{cid}: " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    splits = defaultdict(set)
    for r in L["manifest"]:
        split = L["chia_tap"].get(r["file"])
        if r["source"] != "real":
            if split == "test":
                flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 3",
                     "dữ liệu synthetic nằm trong tập test")
            continue
        if r["person_id"] and split in ("train", "test"):
            splits[r["person_id"]].add(split)
    for pid, ss in splits.items():
        if {"train", "test"} <= ss:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} có clip ở cả train và test")

    mt = L["muc_tieu"]
    muc_tieu = mt["muc_tieu_moi_o"]
    dem = Counter()
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        nguoi = L["nguoi"].get(r["person_id"], {})
        pk, light = nguoi.get("phu_kien"), r.get("light")
        if pk in mt["hang"] and light in mt["cot"]:
            dem[(pk, light)] += 1
    for pk in mt["hang"]:
        for light in mt["cot"]:
            n = dem[(pk, light)]
            if n < muc_tieu:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                     f"{n}/{muc_tieu} clip thật")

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
    ev_map = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, frs in L["frames"].items():
        by_frame = {int(r["frame"]): r for r in frs}
        evs = L["events"].get(clip, [])
        valid_evs = []
        norm_evs = []
        # a) Sự kiện -> nhãn frame
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if ten not in ev_map:
                continue
            norm_evs.append((min(s, t), max(s, t), ten))
            if t < s:
                continue
            valid_evs.append((s, t, ten, e["row"]))
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            seg = [by_frame[f] for f in range(s, t + 1) if f in by_frame]
            if not seg:
                continue
            if ten == "eyes_closed":
                n_open = sum(1 for r in seg if r["eye"] == "open")
                if n_open > 0:
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed có {n_open}/{len(seg)} frame eye=open")
            else:
                col, val = ev_map[ten]
                n_ok = sum(1 for r in seg if r[col] == val)
                if n_ok * 2 < len(seg):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: {ten} chỉ {n_ok}/{len(seg)} frame có {col}={val}")
        # b) Nhãn frame -> thiếu sự kiện
        fnums = [int(r["frame"]) for r in frs]
        for ten, (col, val) in ev_map.items():
            min_len = SO_FRAME_TOI_THIEU[ten]
            for i0, i1 in runs([r[col] == val for r in frs]):
                run_len = i1 - i0 + 1
                if run_len < min_len:
                    continue
                s, t = fnums[i0], fnums[i1]
                covered = any(
                    et == ten and max(0, min(et_end, t) - max(et_start, s) + 1) * 2 >= run_len
                    for et_start, et_end, et in norm_evs
                )
                if not covered:
                    flag("dms", clip, f"{s}-{t}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{col}={val} liên tục {run_len} frame nhưng thiếu sự kiện {ten}")
        # c) Nhãn frame ngoài tập GIA_TRI
        bad_frames = []
        bad_cols = defaultdict(set)
        for r in frs:
            f = int(r["frame"])
            for col, allowed in GIA_TRI.items():
                if r[col] not in allowed:
                    bad_frames.append(f)
                    bad_cols[f].add(f"{col}={r[col]!r}")
        for s, t in gop_frame(bad_frames):
            mau = sorted({x for f in range(s, t + 1) for x in bad_cols[f]})[:3]
            flag("dms", clip, f"{s}-{t}", "gia_tri_khong_hop_le", "cao", "DMS",
                 "nhãn ngoài GIA_TRI: " + ", ".join(mau))
        # d) Hai sự kiện cùng loại chồng nhau
        by_type = defaultdict(list)
        for s, t, ten, row in valid_evs:
            by_type[ten].append((s, t, row))
        for ten, items in by_type.items():
            items.sort()
            for i in range(len(items) - 1):
                s1, t1, r1 = items[i]
                for s2, t2, r2 in items[i + 1:]:
                    if s2 > t1:
                        break
                    ov_s, ov_t = max(s1, s2), min(t1, t2)
                    flag("dms", clip, f"{ov_s}-{ov_t}", "chong_lan", "cao", "DMS",
                         f"dòng {r1} & {r2}: {ten} chồng nhau ({s1}-{t1} vs {s2}-{t2})")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, frs in L["frames"].items():
        diem_f = {int(r["frame"]): diem_dung_duoc(L, clip, int(r["frame"])) for r in frs}
        segs = []
        for mat in ("mattrai", "matphai"):
            ear_f = {int(r["frame"]): ear_mat(diem_f[int(r["frame"])], mat) for r in frs}
            open_vals = [ear_f[int(r["frame"])] for r in frs
                         if r["eye"] == "open" and ear_f[int(r["frame"])] is not None]
            if not open_vals:
                continue
            med = statistics.median(open_vals)
            if med <= 0:
                continue
            nguong = 0.45 * med
            bad = [int(r["frame"]) for r in frs
                   if r["eye"] == "open" and ear_f[int(r["frame"])] is not None
                   and ear_f[int(r["frame"])] < nguong]
            for s, t in gop_frame(bad):
                if t - s + 1 >= 5:
                    segs.append([s, t, [f"{mat}(med={med:.2f})"]])
        segs.sort(key=lambda x: (x[0], x[1]))
        merged = []
        for s, t, info in segs:
            if merged and s <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], t)
                merged[-1][2].extend(info)
            else:
                merged.append([s, t, list(info)])
        for s, t, info in merged:
            flag("dms", clip, f"{s}-{t}", "ear_vs_nhan", "tb", "DMS×Bài 3",
                 f"eye=open nhưng EAR < 45% mức mở: {', '.join(info)}")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    for clip, frs in L["frames"].items():
        loi = defaultdict(dict)  # quy_tac -> {frame: chi_tiet}
        for r in frs:
            f = int(r["frame"])
            pts = L["diem"].get((clip, f), [])

            # 1. Trùng point_id trong cùng group
            dem = Counter((p["group"], p["point_id"]) for p in pts)
            trung = sorted({pid for (_, pid), n in dem.items() if n > 1})
            if trung:
                loi["trung_point_id"][f] = f"trùng point_id {','.join(trung)}"

            # 2. Thiếu hẳn skeleton (không có dòng nào cho skeleton đó)
            co_sk = {p["skeleton"] for p in pts}
            thieu = [s for s in SKELETON if s not in co_sk]
            if thieu:
                loi["thieu_skeleton"][f] = f"thiếu skeleton {','.join(thieu)}"

            # 3. Điểm vừa occluded=1 vừa outside=1
            xung_dot = [p["point_id"] for p in pts if p["occluded"] == "1" and p["outside"] == "1"]
            if xung_dot:
                loi["occ_va_out"][f] = f"occluded=1 và outside=1 tại điểm {','.join(xung_dot[:5])}"

            # 4. Đảo trái/phải theo ảnh (x nhỏ hơn nằm bên trái ảnh)
            diem = diem_dung_duoc(L, clip, f)
            dao = []
            for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
                xs_t = [diem[i][0] for i in SKELETON[trai] if i in diem]
                xs_p = [diem[i][0] for i in SKELETON[phai] if i in diem]
                if xs_t and xs_p and (sum(xs_t) / len(xs_t)) >= (sum(xs_p) / len(xs_p)):
                    dao.append(f"{trai}>={phai}")
            if dao:
                loi["dao_trai_phai"][f] = "đảo trái/phải theo ảnh: " + ", ".join(dao)

        for quy_tac, info in loi.items():
            for s, e in gop_frame(info.keys()):
                flag("dms", clip, f"{s}-{e}", quy_tac, "cao", "Bài 3", info[s])

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    import numpy as np
    from PIL import Image, ImageDraw

    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (int(im["width"]), int(im["height"])) for im in L["coco"]["images"]}

    def ve_mask(a, w, h):
        """Vẽ mọi polygon của annotation ra mảng bool (h, w)."""
        img = Image.new("1", (w, h), 0)
        dr = ImageDraw.Draw(img)
        seg = a.get("segmentation")
        if isinstance(seg, list):
            for poly in seg:
                if isinstance(poly, list) and len(poly) >= 6:
                    dr.polygon([(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)], fill=1)
        return np.array(img, dtype=bool)

    def visible(p):
        return p is not None and p["x"] != "" and p["y"] != "" and p["occluded"] == "0" and p["outside"] == "0"

    for img_id, anns in L["anh"].items():
        if img_id not in kich_thuoc:
            continue
        w, h = kich_thuoc[img_id]
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        masks = {b["id"]: ve_mask(b, w, h) for b in belts}
        cheo = [b for b in belts if b.get("attributes", {}).get("part") == "diagonal"]

        # 1) belt=fastened nhưng ghế không có mặt nạ dây chéo
        ghe_co_nguoi = {p.get("attributes", {}).get("seat") for p in persons}

        def mask_cua_nguoi_ghe_khac(p):
            """Có mặt nạ dây chéo nằm trên người này nhưng ghi ghế không ai ngồi -> lỗi seat (Bài 1), không phải thiếu mask."""
            x, y, bw, bh = p["bbox"]
            for b in cheo:
                bx, by, bbw, bbh = b["bbox"]
                cx, cy = bx + bbw / 2, by + bbh / 2
                if x <= cx <= x + bw and y <= cy <= y + bh and b.get("attributes", {}).get("seat") not in ghe_co_nguoi:
                    return True
            return False

        def vai_bi_che(p):
            """Cả hai vai (6, 7) không Visible -> không có căn cứ thấy dây chéo (thuộc belt_khong_can_cu)."""
            pts = L["pose"].get(p["id"], {})
            return bool(pts) and not visible(pts.get(6)) and not visible(pts.get(7))

        for p in persons:
            at = p.get("attributes", {})
            s = at.get("seat")
            if at.get("belt") == "fastened" and s:
                if mask_cua_nguoi_ghe_khac(p) or vai_bi_che(p):
                    continue
                if not any(b.get("attributes", {}).get("seat") == s for b in cheo):
                    flag("oms", img_id, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                         f"{s} belt=fastened nhưng không có mặt nạ seatbelt part=diagonal")

        # 2) cổ tay Visible nằm trong mặt nạ dây chéo (chỉ tô pixel nhìn thấy)
        for p in persons:
            pts = L["pose"].get(p["id"], {})
            for b in cheo:
                m = masks[b["id"]]
                trung_tay = []
                for k in (10, 11):
                    q = pts.get(k)
                    if not visible(q):
                        continue
                    x, y = int(round(float(q["x"]))), int(round(float(q["y"]))) 
                    if 0 <= x < w and 0 <= y < h and m[y, x]:
                        trung_tay.append(k)
                if trung_tay:
                    flag("oms", img_id, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"cổ tay {trung_tay} (Visible) của person {p['id']} nằm trong mặt nạ dây chéo "
                         f"{b.get('attributes', {}).get('seat', '?')}")

        # 3) hai mặt nạ trùng > 30% diện tích mặt nạ nhỏ hơn
        for i in range(len(belts)):
            for j in range(i + 1, len(belts)):
                m1, m2 = masks[belts[i]["id"]], masks[belts[j]["id"]]
                min_area = min(int(m1.sum()), int(m2.sum()))
                if min_area <= 0:
                    continue
                ti = int(np.logical_and(m1, m2).sum()) / min_area
                if ti > 0.30:
                    flag("oms", img_id, f"ann={belts[i]['id']};{belts[j]['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ seatbelt chồng {ti:.0%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]

    def _co_toa_do(r):
        return r is not None and r.get("x", "") != "" and r.get("outside") == "0"

    def _visible(r):
        return _co_toa_do(r) and r.get("occluded") == "0"

    for img, anns in sorted(L["anh"].items()):
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            aid = a["id"]
            pts = L["pose"].get(aid)
            if not pts:
                flag("oms", img, f"ann={aid}", "thieu_pose", "cao", "Bài 4",
                     "person không có skeleton pose 17 điểm")
                continue

            occ_out = [p for p, r in sorted(pts.items())
                       if r.get("occluded") == "1" and r.get("outside") == "1"]
            if occ_out:
                flag("oms", img, f"ann={aid}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm {occ_out} vừa occluded=1 vừa outside=1")

            so_vis = sum(1 for r in pts.values() if _visible(r))
            con_moc_dau = any(_co_toa_do(pts.get(p)) for p in MOC_DAU)
            scopes = {r.get("scope", "").strip() for r in pts.values() if r.get("scope", "").strip()}
            if so_vis < NGUONG_POSE_VISIBLE and con_moc_dau and "UNCERTAIN_SCOPE" not in scopes:
                flag("oms", img, f"ann={aid}", "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {so_vis}/17 điểm Visible (<{NGUONG_POSE_VISIBLE}), còn mốc đầu nhưng thiếu UNCERTAIN_SCOPE")

            loi_lr = []
            for p_r, p_l, ten_cap in ((6, 7, "vai"), (12, 13, "hông")):
                rr, rl = pts.get(p_r), pts.get(p_l)
                if _co_toa_do(rr) and _co_toa_do(rl) and float(rl["x"]) >= float(rr["x"]):
                    loi_lr.append(f"{ten_cap}: x({p_l})={rl['x']} >= x({p_r})={rr['x']}")
            if loi_lr:
                flag("oms", img, f"ann={aid}", "pose_dao_lr", "cao", "Bài 4",
                     "đảo L/R theo ảnh (" + "; ".join(loi_lr) + ")")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    ho = ("nguyen", "tran", "le", "pham", "hoang", "huynh", "phan", "vu", "vo", "dang",
          "bui", "do", "ho", "ngo", "duong", "ly", "truong", "dinh", "lam", "ta", "dau",
          "dao", "mai", "cao", "luong", "ton", "tong", "quach", "trinh", "la", "luu")
    ten = re.compile(r"\b(?:" + "|".join(ho) + r")[._][a-z]{2,}")
    toa_do = re.compile(r"\b\d{1,3}\.\d{3,}\b")
    bien_so = re.compile(r"\b\d{2}[A-Z]\d?-\d{3}\.\d{2}\b")
    for r in L["manifest"]:
        text = r["file"] + " " + r["ghi_chu"]
        if ten.search(text):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_ten_nang_cao", "cao", "Ô 2",
                 "tên dạng họ_tên chữ thường/dấu chấm/gạch dưới")
        if toa_do.search(text) and not re.search(r"GPS|gps", text):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2",
                 "toạ độ dạng số thực không kèm chữ GPS")
        m = bien_so.search(text)
        if m:
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2",
                 f"biển số {m.group(0)}")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    scen_of = {}
    for r in L["manifest"]:
        if r["file"].endswith(".mp4"):
            scen_of[r["file"][:-4]] = r["scenario"]
    for clip, frs in L["frames"].items():
        bad_mar = []
        for r in frs:
            if r["mouth"] == "yawn":
                continue
            f = int(r["frame"])
            val = mar(diem_dung_duoc(L, clip, f))
            if val is not None and val >= 0.60:
                bad_mar.append(f)
        for s, t in gop_frame(bad_mar):
            if t - s + 1 >= 10:
                flag("dms", clip, f"{s}-{t}", "mar_vs_nhan", "tb", "DMS×Bài 3 (+)",
                     f"MAR >= 0.60 liên tục {t - s + 1} frame nhưng mouth != yawn")
        sc = scen_of.get(clip)
        kb = L["kich_ban"].get(sc) if sc else None
        if not kb:
            continue
        ky_vong = kb.get("su_kien_ky_vong", "").strip()
        if not ky_vong or ky_vong == "-":
            continue
        exp = {}
        for part in ky_vong.split(";"):
            if "=" in part:
                k, v = part.split("=", 1)
                exp[k.strip()] = int(v.strip())
        act = Counter(e["event"] for e in L["events"].get(clip, []))
        diffs = [f"{k}: thực tế {act.get(k, 0)} != kỳ vọng {v}"
                 for k, v in exp.items() if act.get(k, 0) != v]
        if diffs:
            flag("dms", clip, "", "lech_kich_ban", "thap", "DMS (+)",
                 f"kịch bản {sc}: " + "; ".join(diffs))

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]
    vung = L["vung_ghe"]

    def _co_toa_do(r):
        return r is not None and r.get("x", "") != "" and r.get("outside") == "0"

    def _visible(r):
        return _co_toa_do(r) and r.get("occluded") == "0"

    def _person_trong_box(p_bbox, c_bbox):
        px, py, pw, ph = p_bbox
        cx, cy, cw, ch = c_bbox
        pcx, pcy = px + pw / 2.0, py + ph / 2.0
        if cx <= pcx <= cx + cw and cy <= pcy <= cy + ch:
            return True
        ix = max(0.0, min(cx + cw, px + pw) - max(cx, px))
        iy = max(0.0, min(cy + ch, py + ph) - max(cy, py))
        return (pw * ph > 0) and ((ix * iy) / (pw * ph) >= 0.5)

    for img, anns in sorted(L["anh"].items()):
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        cseats = [a for a in anns if ten[a["category_id"]] == "child_seat"]

        for a in persons:
            aid = a["id"]
            at = a.get("attributes", {})
            pts = L["pose"].get(aid)
            if not pts:
                continue

            p12, p13 = pts.get(12), pts.get(13)
            if _co_toa_do(p12) and _co_toa_do(p13) and at.get("seat"):
                hx = (float(p12["x"]) + float(p13["x"])) / 2.0
                hy = (float(p12["y"]) + float(p13["y"])) / 2.0
                ghe_hong = [s for s, (x1, y1, x2, y2) in vung.items()
                            if x1 <= hx <= x2 and y1 <= hy <= y2]
                if ghe_hong and at["seat"] not in ghe_hong:
                    flag("oms", img, f"ann={aid}", "seat_theo_hong", "tb", "Bài 1×Bài 4",
                         f"trung điểm hông ({hx:.1f},{hy:.1f}) thuộc {ghe_hong[0]}, nhưng nhãn seat={at['seat']}")

            if at.get("belt") == "fastened" and not _visible(pts.get(6)) and not _visible(pts.get(7)):
                flag("oms", img, f"ann={aid}", "belt_khong_can_cu", "tb", "Bài 1×Bài 4",
                     "belt=fastened nhưng cả hai vai (6, 7) không Visible — cần mở ảnh kiểm tra")

        for cs in cseats:
            cs_id = cs["id"]
            cs_seat = cs.get("attributes", {}).get("seat")
            co_nguoi_trong_ghe = False
            for p in persons:
                if _person_trong_box(p["bbox"], cs["bbox"]):
                    co_nguoi_trong_ghe = True
                    p_seat = p.get("attributes", {}).get("seat")
                    if p_seat and cs_seat and p_seat != cs_seat:
                        flag("oms", img, f"ann={p['id']};{cs_id}", "ghe_tre_lech", "tb", "Bài 1",
                             f"person #{p['id']} (seat={p_seat}) nằm trong child_seat #{cs_id} (seat={cs_seat})")

            co_tre_cung_ghe = any(
                p.get("attributes", {}).get("age") == "child"
                and p.get("attributes", {}).get("seat") == cs_seat
                for p in persons
            )
            if cs_seat and not co_tre_cung_ghe and not co_nguoi_trong_ghe:
                flag("oms", img, f"ann={cs_id}", "ghe_tre_khong_tre", "thap", "Bài 1",
                     f"child_seat #{cs_id} tại {cs_seat} không có nhãn person age=child — mở ảnh xem ghế trống hay thiếu nhãn trẻ")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    def _la_dao_lr(diem):
        for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
            xs_t = [diem[i][0] for i in SKELETON[trai] if i in diem]
            xs_p = [diem[i][0] for i in SKELETON[phai] if i in diem]
            if xs_t and xs_p and (sum(xs_t) / len(xs_t)) >= (sum(xs_p) / len(xs_p)):
                return True
        return False

    for clip, frs in L["frames"].items():
        loi = defaultdict(dict)  # (quy_tac, muc) -> {frame: chi_tiet}
        prev_f, prev_c, prev_dao, prev_ngoai_sk = None, {}, False, set()

        for r in frs:
            f = int(r["frame"])
            x1, y1 = float(r["face_x1"]), float(r["face_y1"])
            x2, y2 = float(r["face_x2"]), float(r["face_y2"])
            rong_mat = x2 - x1
            diem = diem_dung_duoc(L, clip, f)
            cur_dao = _la_dao_lr(diem)

            # 1. Điểm nằm ngoài hộp mặt
            ngoai = sorted(pid for pid, (x, y) in diem.items()
                           if x < x1 or x > x2 or y < y1 or y > y2)
            cur_ngoai_sk = {sk for sk, pids in SKELETON.items() if any(i in ngoai for i in pids)}
            if ngoai:
                loi[("diem_ngoai_hop", "tb")][f] = f"điểm ngoài hộp mặt: {','.join(map(str, ngoai[:5]))}"

            # 2. Tâm skeleton nhảy > 10% bề rộng mặt giữa 2 frame liên tiếp
            # Bỏ qua bước chuyển vào/ra đoạn dao_trai_phai hoặc skeleton đang có diem_ngoai_hop để tránh cờ nhầm dây chuyền
            cur_c = {}
            for sk, pids in SKELETON.items():
                pts = [diem[i] for i in pids if i in diem]
                if pts:
                    cur_c[sk] = (sum(p[0] for p in pts) / len(pts),
                                 sum(p[1] for p in pts) / len(pts))
            if prev_f is not None and f == prev_f + 1 and rong_mat > 0 and not (cur_dao or prev_dao):
                nhay = []
                for sk, c in cur_c.items():
                    if sk in prev_c and sk not in cur_ngoai_sk and sk not in prev_ngoai_sk:
                        dist = math.hypot(c[0] - prev_c[sk][0], c[1] - prev_c[sk][1])
                        if dist > 0.10 * rong_mat:
                            nhay.append(f"{sk}({dist / rong_mat:.0%})")
                if nhay:
                    loi[("nhay_diem", "tb")][f] = "skeleton nhảy >10% rộng mặt: " + ", ".join(nhay)
            prev_f, prev_c, prev_dao, prev_ngoai_sk = f, cur_c, cur_dao, cur_ngoai_sk

            # 3. Thứ tự dọc mắt < mũi < miệng (mức thấp; bỏ qua khi head=up vì mặt ngửa với camera táp-lô là hợp lệ)
            if r.get("head") != "up":
                ym = [diem[i][1] for i in SKELETON["mattrai"] + SKELETON["matphai"] if i in diem]
                yn = [diem[i][1] for i in SKELETON["songmui"] if i in diem]
                yo = [diem[i][1] for i in SKELETON["moingoai"] + SKELETON["moitrong"] if i in diem]
                sai_doc = []
                if ym and yn and (sum(ym) / len(ym)) >= (sum(yn) / len(yn)):
                    sai_doc.append("mat>=mui")
                if yn and yo and (sum(yn) / len(yn)) >= (sum(yo) / len(yo)):
                    sai_doc.append("mui>=mieng")
                if sai_doc:
                    loi[("thu_tu_doc", "thap")][f] = "sai thứ tự dọc: " + ", ".join(sai_doc)

        for (quy_tac, muc), info in loi.items():
            for s, e in gop_frame(info.keys()):
                flag("dms", clip, f"{s}-{e}", quy_tac, muc, "Bài 3", info[s])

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
