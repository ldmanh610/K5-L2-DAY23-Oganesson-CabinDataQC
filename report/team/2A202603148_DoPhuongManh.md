# Báo cáo cá nhân · Day 23

- MSSV: 2A202603148
- Họ và tên: Đỗ Phương Mạnh
- Tên nhóm: Oganesson (K5 - L2)

## Phần việc và bằng chứng

| Việc | Bằng chứng |
| --- | --- |
| **TODO-6** `todo6_bai2_mat_na` (Bài 2 – mặt nạ dây an toàn) | `src/kiem_cabin.py`, nhánh `feat/manhdo-oms-mask` |
| Kiểm tay nửa đầu cờ OMS mức `cao` (Bài 1 + Bài 2) trên `CAB-B01` | 6 dòng trong `ket-qua/issue_manhdo.csv` (Trang gom và đánh lại mã `I-xxx`), ảnh cắt trong `ket-qua/issue/oms_*.png` |
| Kiểm 2 ảnh OMS không bị cờ | `ket-qua/issue/oms_5_ngoai_co_hop_le.png`, `ket-qua/issue/oms_30_ngoai_co_hop_le.png` |
| Kiểm chéo | Review PR của Trang (TODO-1, TODO-2); PR của mình nhờ Đức Mạnh review |
| Unit test TODO-6 | `tests/test_todo6.py`: 12 test, gồm 5 ca sai → đúng 1 cờ mỗi ca, 6 ca hợp lệ/biên → 0 cờ, và 1 test chấm trên CAB-L01 (đủ lỗi Bài 2, 0 cờ nhầm). `python -m unittest discover tests` chạy qua cả 20 test |
| Hỗ trợ OMS nâng cao (điểm cộng của Đức Mạnh) | `ket-qua/oms_nang_cao_doi_chung.md`: 5 lỗi thật và 9 mẫu hợp lệ đối chứng trên CAB-B01 đã mở ảnh, kèm logic gợi ý và giới hạn cho 4 quy tắc |

**TODO-6 làm gì:** vẽ từng polygon `seatbelt` thành mask nhị phân bằng `PIL.ImageDraw.polygon`, rồi dùng `numpy` để kiểm 3 quy tắc:

1. `thieu_mat_na`: person `belt=fastened` nhưng cùng ghế không có mask `part=diagonal`. Có 2 ngoại lệ được bỏ qua để tránh cờ nhầm:
   - cả hai vai (pose 6, 7) đều không Visible. Khi đó không có căn cứ để thấy dây chéo, nên đây là lỗi đoán `belt` thuộc `belt_khong_can_cu`, không phải lỗi mask.
   - có mask diagonal nằm trên người đó nhưng ghi ghế không ai ngồi. Đây là lỗi `seat` (Bài 1), mask không thiếu.
2. `mat_na_phu_tay`: cổ tay 10/11 Visible (`occluded=0`, `outside=0`) rơi vào pixel của mask diagonal. `vi_tri = ann=<mask>;<person>`.
3. `mat_na_trung`: hai mask seatbelt cùng ảnh có giao / diện tích mask nhỏ hơn > 30%.

**Kết quả trên lô luyện `CAB-L01`:** `that_day_khong_mask` 1/1, `mask_phu_tay` 1/1, **0 cờ nhầm** từ Bài 2. Bản đầu có 2 cờ nhầm là ảnh 3 `ann=19` (lỗi seat theo hông) và ảnh 13 `ann=73` (che ngực, đoán belt); thêm 2 ngoại lệ trên thì hết. Tự test thêm 6 ca giả lập (3 ca sai → 3 cờ, 3 ca đúng → 0 cờ), trong đó có ca `mat_na_trung` vì lô luyện không có lỗi này.

**Kết quả trên lô chấm `CAB-B01`** (chỉ tính phần Bài 1 + Bài 2): 6 cờ OMS mức cao, đã mở cả 6 và cả 6 đều là `loi_that`:

| Ảnh | vi_tri | quy_tac | Kết luận |
| --- | --- | --- | --- |
| 3 | ann=15;18 | trung_ghe | ann=18 ngồi S4 nhưng gán S5 |
| 9 | ann=51 | tre_ghe_lai | tài xế người lớn bị gán child |
| 12 | ann=85 | thieu_thuoc_tinh | thiếu belt (thấy dây → fastened) |
| 17 | ann=117 | thieu_mat_na | S2 có dây chéo trên ảnh nhưng không có mask diagonal |
| 19 | ann=131;132 | mat_na_trung | 2 mask lap S1 trùng 92% |
| 21 | ann=146;145 | mat_na_phu_tay | mask chéo tô qua bàn tay phải |

**Mẫu ngoài cờ:**
- Ảnh 5 và 30: không thấy lỗi Bài 1/Bài 2.
- Ảnh 33 `ann=219` và ảnh 38 `ann=246`: `belt=fastened` mà không có mask diagonal cùng ghế, nhưng TODO-6 cố ý không cờ.
  - Ảnh 33: ngực bị laptop che, 2 vai Occluded → đoán belt, ứng viên `belt_khong_can_cu`.
  - Ảnh 38: đầu nghiêng sang S4 nhưng hông và dây ở S3 → ứng viên `seat_theo_hong`.
  - Đã chuyển 2 ca này cho Đức Mạnh (OMS nâng cao).

## Điều rút ra

Cờ `mat_na_phu_tay` ở ảnh 21 cho thấy vì sao mỗi cờ chỉ là một câu hỏi. Script chỉ biết **một điểm** cổ tay nằm trong mask. Phải mở ảnh mới thấy bàn tay thật sự đặt **trước** dây và mask tô liền qua tay, sai nguyên tắc "chỉ tô pixel nhìn thấy". Nếu tay chỉ chạm mép dây, hoặc mask đã được cắt quanh bàn tay mà điểm cổ tay nằm sát biên, thì đó là ca hợp lệ (`tay_tren_day_hop_le`). Vì vậy mình kiểm điều kiện Visible của điểm cổ tay, và vẫn mở ảnh từng cờ trước khi kết luận.

Lỗi có thể lọt: mask lệch biên hoặc tô rộng sang áo mà không chạm cổ tay, mask phủ khuỷu tay hoặc cẳng tay (script chỉ kiểm điểm 10/11), dây chéo thật bị thiếu ở người có cả hai vai bị che (bị bỏ qua có chủ đích). Các ca này cần kiểm mẫu bằng mắt.
