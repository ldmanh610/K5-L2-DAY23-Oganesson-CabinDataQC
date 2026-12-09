"""Unit tests cho TODO-7 (Bài 4 pose) và tuychon_oms_nang_cao (OMS nâng cao)."""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


def _pt(x, y, occ="0", out="0", scope=""):
    return {"x": str(x), "y": str(y), "occluded": occ, "outside": out, "scope": scope}


def _valid_pose_s1(scope=""):
    """Pose 17 điểm hợp lệ tại ghế S1 (x(L) < x(R) theo ảnh)."""
    pts = {
        1: _pt(980, 440, scope=scope),
        2: _pt(990, 430, scope=scope),
        3: _pt(970, 430, scope=scope),
        4: _pt(1000, 440, scope=scope),
        5: _pt(960, 440, scope=scope),
        6: _pt(1060, 510, scope=scope),  # vai R (phải ảnh)
        7: _pt(900, 510, scope=scope),   # vai L (trái ảnh)
        8: _pt(1070, 590, scope=scope),
        9: _pt(890, 590, scope=scope),
        10: _pt(1050, 640, scope=scope),
        11: _pt(910, 640, scope=scope),
        12: _pt(1030, 700, scope=scope),  # hông R
        13: _pt(930, 700, scope=scope),   # hông L
        14: _pt(1030, 760, scope=scope),
        15: _pt(930, 760, scope=scope),
        16: _pt(1030, 790, scope=scope),
        17: _pt(930, 790, scope=scope),
    }
    return pts


VUNG_GHE = {
    "S1": [770, 430, 1190, 800],
    "S2": [90, 430, 510, 800],
    "S3": [830, 120, 1100, 400],
    "S4": [530, 120, 750, 400],
    "S5": [180, 120, 450, 400],
}


class OmsPoseAndAdvancedTest(unittest.TestCase):
    def _lot(self, anns, pose):
        return {
            "ten_lop": {1: "person", 2: "child_seat", 3: "item", 4: "seatbelt"},
            "anh": {1: anns},
            "pose": pose,
            "vung_ghe": VUNG_GHE,
        }

    def test_todo7_missing_pose_and_occ_out_and_lr_swap(self):
        swapped = _valid_pose_s1()
        swapped[6], swapped[7] = _pt(900, 510), _pt(1060, 510)  # vai đảo L/R
        occ_out = _valid_pose_s1()
        occ_out[14] = _pt(1030, 760, occ="1", out="1")

        L = self._lot(
            [
                {"id": 1, "category_id": 1, "bbox": [850, 400, 250, 380], "attributes": {"seat": "S1"}},
                {"id": 2, "category_id": 1, "bbox": [850, 400, 250, 380], "attributes": {"seat": "S1"}},
                {"id": 3, "category_id": 1, "bbox": [850, 400, 250, 380], "attributes": {"seat": "S1"}},
            ],
            {2: swapped, 3: occ_out},
        )
        with patch.object(qc, "FLAGS", []):
            qc.todo7_bai4_pose(L)
            rules = {(f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
            self.assertEqual(rules, {
                ("ann=1", "thieu_pose"),
                ("ann=2", "pose_dao_lr"),
                ("ann=3", "pose_occ_out"),
            })

    def test_todo7_crossed_arms_valid_and_scope_rule(self):
        crossed = _valid_pose_s1()
        # Khoanh tay: cổ tay 11 (L) nằm bên phải cổ tay 10 (R) -> HỢP LỆ
        crossed[10] = _pt(910, 620)
        crossed[11] = _pt(1050, 620)

        # Chỉ 5 điểm đầu Visible, thiếu scope -> LỖI
        low_no_scope = {p: _pt(980, 500, occ="1") for p in range(1, 18)}
        for p in range(1, 6):
            low_no_scope[p] = _pt(970 + p, 440, occ="0")
        low_no_scope[6], low_no_scope[7] = _pt(1060, 510, occ="1"), _pt(900, 510, occ="1")
        low_no_scope[12], low_no_scope[13] = _pt(1030, 700, occ="1"), _pt(930, 700, occ="1")

        # Chỉ 5 điểm đầu Visible nhưng đã ghi UNCERTAIN_SCOPE -> HỢP LỆ
        low_with_scope = {p: dict(r, scope="UNCERTAIN_SCOPE") for p, r in low_no_scope.items()}

        L = self._lot(
            [
                {"id": 10, "category_id": 1, "bbox": [850, 400, 250, 380], "attributes": {"seat": "S1"}},
                {"id": 11, "category_id": 1, "bbox": [850, 400, 250, 380], "attributes": {"seat": "S1"}},
                {"id": 12, "category_id": 1, "bbox": [850, 400, 250, 380], "attributes": {"seat": "S1"}},
            ],
            {10: crossed, 11: low_no_scope, 12: low_with_scope},
        )
        with patch.object(qc, "FLAGS", []):
            qc.todo7_bai4_pose(L)
            self.assertEqual([(f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS],
                             [("ann=11", "pose_thieu_scope")])

    def test_tuychon_oms_nang_cao_all_four_rules_and_valid_traps(self):
        # 1. Hông ở S1 nhưng nhãn seat=S2 -> seat_theo_hong
        p_wrong_seat = _valid_pose_s1()
        # 2. belt=fastened, cả 2 vai occluded -> belt_khong_can_cu
        p_no_sh = _valid_pose_s1()
        p_no_sh[6] = _pt(1060, 510, occ="1")
        p_no_sh[7] = _pt(900, 510, occ="1")
        # 3. belt=fastened, che chân nhưng 2 vai Visible -> HỢP LỆ
        p_legs_occ = _valid_pose_s1()
        for k in (14, 15, 16, 17):
            p_legs_occ[k] = _pt(980, 760, occ="1")

        L = self._lot(
            [
                {"id": 21, "category_id": 1, "bbox": [850, 400, 250, 380],
                 "attributes": {"seat": "S2", "age": "adult", "belt": "fastened"}},
                {"id": 22, "category_id": 1, "bbox": [850, 400, 250, 380],
                 "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                {"id": 23, "category_id": 1, "bbox": [850, 400, 250, 380],
                 "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                # 4. child_seat ở S4 nhưng child nằm bên trong bị gán S5 -> ghe_tre_lech (KHÔNG cờ ghe_tre_khong_tre)
                {"id": 30, "category_id": 2, "bbox": [590, 170, 90, 160], "attributes": {"seat": "S4"}},
                {"id": 31, "category_id": 1, "bbox": [595, 200, 80, 115],
                 "attributes": {"seat": "S5", "age": "child", "belt": "unknown"}},
                # 5. child_seat ở S3 không có trẻ -> ghe_tre_khong_tre (mức thap)
                {"id": 32, "category_id": 2, "bbox": [910, 170, 90, 160], "attributes": {"seat": "S3"}},
            ],
            {21: p_wrong_seat, 22: p_no_sh, 23: p_legs_occ},
        )
        with patch.object(qc, "FLAGS", []):
            qc.tuychon_oms_nang_cao(L)
            got = {(f["vi_tri"], f["quy_tac"], f["muc"]) for f in qc.FLAGS}
            self.assertEqual(got, {
                ("ann=21", "seat_theo_hong", "tb"),
                ("ann=22", "belt_khong_can_cu", "tb"),
                ("ann=31;30", "ghe_tre_lech", "tb"),
                ("ann=32", "ghe_tre_khong_tre", "thap"),
            })


if __name__ == "__main__":
    unittest.main()
