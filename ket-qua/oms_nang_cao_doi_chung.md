# Hỗ trợ OMS nâng cao: ứng viên lỗi và mẫu đối chứng trên CAB-B01

Người soạn: **Đỗ Phương Mạnh** (hỗ trợ **Đức Mạnh**, chủ hàm `tuychon_oms_nang_cao`).

Cả bảng dưới đây đã được đối chiếu bằng mắt qua `python src/xem.py oms lo/CAB-B01 <id>`. Ảnh cắt nằm trong `ket-qua/issue/`. Phần này dùng làm bằng chứng cho mục điểm cộng: 1,5đ cho quy tắc đúng kèm lỗi tìm được, 1,0đ cho mẫu hợp lệ đối chứng kèm giải thích giới hạn.

## 1. Lỗi thật (nên được quy tắc nâng cao bắt)

| Ảnh | vi_tri | Quy tắc gợi ý | Quan sát | Ảnh cắt |
| --- | --- | --- | --- | --- |
| 33 | ann=219 | `belt_khong_can_cu` | Ngực bị laptop che, 2 vai (6, 7) Occluded, không có mặt nạ dây chéo nhưng vẫn ghi `belt=fastened` → phải là `unknown` | `ket-qua/issue/oms_33_ann219_belt_khong_can_cu.png` |
| 38 | ann=246 | `seat_theo_hong` | Đầu nghiêng sang S4, nhưng hông (trung điểm 12–13) và dây nằm ở S3, trong khi `seat=S4` → sửa thành S3 | `ket-qua/issue/oms_38_ann246_seat_theo_hong.png` |
| 15 | ann=107 | `ghe_tre_lech` (+ `seat_theo_hong`) | Trẻ ngồi trong `child_seat` #106 ở S4 nhưng ghi `seat=S5` → sửa thành S4 | `ket-qua/issue/oms_15_ann107_ghe_tre_lech.png` |
| 36 | ann=237 | `ghe_tre_khong_tre` | `child_seat` S3 **có trẻ thật** trong ghế nhưng không có box `person age=child` → bổ sung person child, S3 | `ket-qua/issue/oms_36_ann237_thieu_tre.png` |
| 3 | ann=18 | `seat_theo_hong` | Hông ở S4 nhưng ghi S5 (lỗi này cũng đã bị `trung_ghe` bắt, xem MD-01) | `ket-qua/issue/oms_3_ann15-18_trung_ghe.png` |

## 2. Mẫu hợp lệ đối chứng (KHÔNG được cờ)

| Ảnh | Annotation | Vì sao hợp lệ | Ảnh cắt |
| --- | --- | --- | --- |
| 31 | ann=206 (S3) | 2 vai bị đánh Occluded, nhưng dây chéo #207 vẫn nhìn thấy rõ → `fastened` có căn cứ (giống ca `che_nhung_thay_day_hop_le` trong lô luyện) | `ket-qua/issue/oms_31_ann206_belt_hop_le_thay_day.png` |
| 37 | child_seat ann=242 (S4) | Ghế trẻ em trống thật → không thiếu nhãn trẻ | `ket-qua/issue/oms_37_ann242_ghe_tre_trong_hop_le.png` |
| 10, 18, 39 | child_seat ann=63 (S3), 128 (S5), 257 (S4) | Ghế trẻ em trống | `xem.py oms` |
| 14, 25, 39 | child_seat 101, 172, 175, 255 | Có person `age=child` cùng ghế, tâm box nằm trong ghế → không lệch | `xem.py oms` |
| 19 | ann=133 (S5) | `occluded=True` (che chân) nhưng vai Visible và có dây chéo → `fastened` đúng | `xem.py oms` |

## 3. Gợi ý logic (đã thử trên CAB-L01 và CAB-B01)

- **`belt_khong_can_cu`**: cờ khi `belt=fastened` **và** cả hai vai 6, 7 đều không Visible **và** cùng ghế không có mặt nạ `diagonal`.
  - Nếu chỉ xét vai thì sẽ cờ nhầm ảnh 31 `ann=206`.
  - Trên CAB-L01 quy tắc này chỉ bắt đúng `ann=73` (`belt_doan`). Trên CAB-B01 chỉ bắt `ann=219`.
- **`seat_theo_hong`**: lấy trung điểm hông `(12, 13)` (điểm có `x` và `outside=0`), tra vào vùng ghế trong `so_do_ghe.json`.
  - Kết quả trên CAB-L01: bắt `ann=19` (đúng đáp án) và `ann=13`. `ann=13` thực chất là lỗi seat đã có trong đáp án dưới loại `trung_ghe`, nên grader tính nó là cờ nhầm của phần **điểm cộng**; phần bắt buộc không bị ảnh hưởng.
  - Kết quả trên CAB-B01: bắt `ann=18`, `ann=107`, `ann=246`.
- **`ghe_tre_lech`**: tâm box person nằm trong box `child_seat` nhưng khác `seat`. Trên CAB-B01 chỉ bắt `ann=107`.
- **`ghe_tre_khong_tre`** (mức `thap`): `child_seat` ở ghế `s` mà không có person `age=child` ở `s`.
  - Trên CAB-B01 có 7 ứng viên: 63, 106, 128, 237, 242, 257 là ghế trống, riêng 106 thuộc ca lệch ghế của ảnh 15.
  - Chỉ 237 là lỗi thật (thiếu trẻ). Precision thấp là đúng bản chất của quy tắc này, vì nó chỉ là câu hỏi và bắt buộc phải mở ảnh.

## 4. Giới hạn

- Quy tắc theo hông phụ thuộc pose: nếu hông bị Outside, hoặc chính pose bị đảo L/R, thì quy tắc không chạy hoặc ra sai.
- `belt_khong_can_cu` không phân biệt được dây bị che hoàn toàn với annotator quên vẽ mặt nạ khi vai không Visible. Cả hai ca đều phải mở ảnh.
- `ghe_tre_khong_tre` không nhìn được pixel, nên ghế trống và ghế có trẻ mà thiếu nhãn trông như nhau với script.
