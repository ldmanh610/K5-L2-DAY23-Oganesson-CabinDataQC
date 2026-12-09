"""Unit test cho TODO-6 (Bài 2 – mặt nạ dây an toàn). Người viết: Đỗ Phương Mạnh."""

import sys
import unittest
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import cham_report as grade
import kiem_cabin as qc

QUY_TAC_BAI2 = {"thieu_mat_na", "mat_na_phu_tay", "mat_na_trung"}


def rect(x, y, w, h):
    return [[x, y, x + w, y, x + w, y + h, x, y + h]]


def person(pid, seat, belt="fastened", bbox=(800, 400, 250, 380)):
    return {"id": pid, "image_id": 1, "category_id": 1, "bbox": list(bbox),
            "attributes": {"seat": seat, "age": "adult", "belt": belt}}


def belt(bid, seat, part, seg, bbox=(0, 0, 1, 1)):
    return {"id": bid, "image_id": 1, "category_id": 2, "bbox": list(bbox), "segmentation": seg,
            "attributes": {"seat": seat, "part": part}}


def diem(x, y, occ="0", out="0"):
    return {"x": str(x), "y": str(y), "occluded": occ, "outside": out}


def pose(wrist=None, vai_occ="0"):
    d = {6: diem(1000, 500, vai_occ), 7: diem(880, 500, vai_occ)}
    if wrist:
        d[10] = diem(*wrist)
    return d


def chay(anns, poses):
    L = {"ten_lop": {1: "person", 2: "seatbelt"},
         "coco": {"images": [{"id": 1, "width": 1280, "height": 800}]},
         "anh": {1: anns}, "pose": defaultdict(dict, poses)}
    with patch.object(qc, "FLAGS", []):
        qc.todo6_bai2_mat_na(L)
        return [(f["quy_tac"], f["vi_tri"]) for f in qc.FLAGS]


DIAG_S1 = rect(900, 500, 150, 200)


class Todo6SaiCoY(unittest.TestCase):
    """Ca sai cố ý: mỗi ca phải ra đúng 1 cờ đúng mã."""

    def test_thieu_mat_na_cheo(self):
        flags = chay([person(1, "S1"), belt(2, "S1", "lap", rect(900, 680, 120, 20))], {1: pose()})
        self.assertEqual(flags, [("thieu_mat_na", "ann=1")])

    def test_mat_na_cheo_sai_ghe_co_nguoi_khac(self):
        # Mặt nạ diagonal ghi S2 trong khi S2 có người -> S1 vẫn thiếu mặt nạ.
        flags = chay([person(1, "S1"), person(3, "S2", bbox=(180, 400, 240, 380)),
                      belt(2, "S2", "diagonal", rect(200, 500, 150, 200), bbox=(200, 500, 150, 200))],
                     {1: pose(), 3: pose()})
        self.assertIn(("thieu_mat_na", "ann=1"), flags)

    def test_mat_na_phu_tay(self):
        flags = chay([person(1, "S1"), belt(2, "S1", "diagonal", DIAG_S1)], {1: pose(wrist=(950, 600))})
        self.assertEqual(flags, [("mat_na_phu_tay", "ann=2;1")])

    def test_mat_na_trung(self):
        flags = chay([person(1, "S1"), belt(2, "S1", "diagonal", DIAG_S1),
                      belt(3, "S1", "diagonal", rect(910, 510, 150, 200))], {1: pose()})
        self.assertEqual(flags, [("mat_na_trung", "ann=2;3")])

    def test_mat_na_lap_ve_lap(self):
        flags = chay([person(1, "S1"), belt(2, "S1", "diagonal", DIAG_S1),
                      belt(3, "S1", "lap", rect(900, 700, 120, 20)), belt(4, "S1", "lap", rect(900, 700, 120, 20))],
                     {1: pose()})
        self.assertEqual(flags, [("mat_na_trung", "ann=3;4")])


class Todo6HopLe(unittest.TestCase):
    """Ca đúng / ca biên: không được ra cờ."""

    def test_tay_ngoai_mat_na(self):
        self.assertEqual(chay([person(1, "S1"), belt(2, "S1", "diagonal", DIAG_S1)], {1: pose(wrist=(1100, 600))}), [])

    def test_co_tay_bi_che_khong_tinh(self):
        # Cổ tay occluded=1 nằm trong mặt nạ: điểm không Visible nên không đủ căn cứ.
        p = pose()
        p[10] = diem(950, 600, occ="1")
        self.assertEqual(chay([person(1, "S1"), belt(2, "S1", "diagonal", DIAG_S1)], {1: p}), [])

    def test_khong_that_day(self):
        self.assertEqual(chay([person(1, "S1", belt="not_fastened")], {1: pose()}), [])

    def test_cheo_va_hong_cham_nhe(self):
        self.assertEqual(chay([person(1, "S1"), belt(2, "S1", "diagonal", DIAG_S1),
                               belt(3, "S1", "lap", rect(900, 697, 150, 20))], {1: pose()}), [])

    def test_hai_vai_bi_che(self):
        # Ngực/vai bị che: thiếu mặt nạ chéo là đúng (không thấy dây), lỗi nằm ở belt -> belt_khong_can_cu.
        self.assertEqual(chay([person(1, "S1")], {1: pose(vai_occ="1")}), [])

    def test_mat_na_tren_nguoi_nhung_ghi_ghe_trong(self):
        # Mặt nạ diagonal S5 nằm trên người ghi S4, S5 trống -> lỗi seat (Bài 1), không phải thiếu mặt nạ.
        flags = chay([person(1, "S4", bbox=(560, 130, 160, 200)),
                      belt(2, "S5", "diagonal", rect(580, 200, 95, 120), bbox=(580, 200, 95, 120))], {1: pose()})
        self.assertEqual(flags, [])


class Todo6LoLuyen(unittest.TestCase):
    """Trên CAB-L01: bắt đủ lỗi Bài 2 và không có cờ nhầm từ quy tắc Bài 2."""

    def test_cab_l01(self):
        L = qc.nap_lo(str(ROOT / "luyen" / "CAB-L01"))
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(L)
            flags = [dict(f) for f in qc.FLAGS if f["quy_tac"] in QUY_TAC_BAI2]
        dap_an = grade.doc_bang(ROOT / "luyen" / "dap_an_CAB-L01.csv", grade.COT_DAP_AN)
        loi, _, bat, tong, dung, nham, *_ = grade.cham(flags, dap_an)
        bai2 = {i for i, r in enumerate(loi) if r["loai"] in {"that_day_khong_mask", "mask_phu_tay", "mask_trung"}}
        self.assertTrue(bai2 <= bat)
        self.assertEqual(sum(nham.values()), 0)


if __name__ == "__main__":
    unittest.main()
