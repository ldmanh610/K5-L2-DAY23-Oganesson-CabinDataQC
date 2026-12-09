# Báo cáo cá nhân · Day 23

- MSSV: 2A202603155
- Họ và tên: Lương Đức Mạnh
- Tên nhóm: Oganesson (`K5 - L2`)

## Phần việc và bằng chứng

### 1. Code QC bắt buộc (`TODO-7` — Bài 4, Pose 17 điểm) & Unit Tests
- Nhánh thực hiện: `feat/ducmanh-oms-pose` (giữ nguyên toàn bộ hàm của 4 thành viên còn lại để merge PR không xung đột).
- Cài đặt hàm `todo7_bai4_pose(L)` trong `src/kiem_cabin.py` gồm 4 kiểm tra chuẩn theo `src/cabin_chuan.py` và `docs/ma-quy-tac.md`:
  1. `thieu_pose` (`cao`): bắt `person` không có dòng nào trong `pose_points.csv`.
  2. `pose_occ_out` (`cao`): bắt điểm vừa `occluded=1` vừa `outside=1`.
  3. `pose_thieu_scope` (`cao`): bắt `person` có `< 6` điểm Visible (`x != ""`, `occluded=0`, `outside=0`), còn mốc đầu (`1–5`) nhưng thiếu `scope=UNCERTAIN_SCOPE`.
  4. `pose_dao_lr` (`cao`): kiểm đảo trái/phải theo ảnh (`L` = số lẻ = bên trái ảnh: `x(7) < x(6)` trên vai và `x(13) < x(12)` trên hông); **không** kiểm cổ tay `(10, 11)` hay khuỷu `(8, 9)` để không cờ nhầm tư thế khoanh tay hợp lệ.
- Kết quả chấm trên lô luyện `luyen/CAB-L01`: **100% Recall & 100% Precision** cho nhóm Bài 4 (`pose_dao_lr`: `1/1`, `pose_thieu_scope`: `1/1`; `0` cờ nhầm trên ca khoanh tay `CAB-L01-024`).
- Bổ sung bộ kiểm thử đơn vị độc lập `tests/test_oms_pose.py` → chạy `python -m unittest discover tests` đạt **11/11 tests PASS**.

### 2. Code quy tắc nâng cao (`tuychon_oms_nang_cao` — nhóm OMS nâng cao, +2,5đ)
- Cài đặt đầy đủ 4 quy tắc trong `src/kiem_cabin.py`:
  1. `seat_theo_hong` (`tb`): tính trung điểm hông `((x12+x13)/2, (y12+y13)/2)` đối chiếu vùng ghế `oms/so_do_ghe.json` (camera trần: `S1`, `S3` bên phải ảnh).
  2. `belt_khong_can_cu` (`tb`): bắt `person` có `belt=fastened` nhưng cả hai vai (`6, 7`) đều không Visible.
  3. `ghe_tre_lech` (`tb`): bắt `person` có tâm (hoặc ≥50% diện tích box) nằm trong box `child_seat` nhưng mang thuộc tính `seat` khác nhau.
  4. `ghe_tre_khong_tre` (`thap`): bắt `child_seat` không có nhãn `person age=child` cùng ghế và không có box `person` nào chồng bên trong (tránh cờ thừa khi đã có `ghe_tre_lech`) — là ứng viên mức thấp bắt buộc mở ảnh xác nhận.
- Kết quả trên `luyen/CAB-L01`: bắt đủ **3/3 (100% Recall)** lỗi điểm cộng OMS nâng cao (`CAB-L01-014` `seat_theo_dau`, `CAB-L01-026` `belt_doan`, `CAB-L01-028` `thieu_tre`).
- **Mẫu hợp lệ đối chứng (không bị cờ nhầm trên cả `CAB-L01` và `CAB-B01`):**
  - Khoanh tay hợp lệ: `CAB-L01` `img=11, ann=63` (`CAB-L01-024`) và `CAB-B01` `img=24, ann=166` (`x(11)=326.9 >= x(10)=284.6`, vai/hông đúng chiều) → **0 cờ nhầm**.
  - Đã ghi đúng `UNCERTAIN_SCOPE`: `CAB-B01` `img=29, ann=198` (`5/17` điểm Visible, có `scope=UNCERTAIN_SCOPE`) → **0 cờ nhầm**.
  - Bị che chân nhưng thấy rõ vai & dây: `CAB-L01` `img=14, ann=77` (`CAB-L01-027`) và `CAB-B01` `img=34, ann=223` (gối `14, 15` bị che sau lưng ghế nhưng vai `6, 7` Visible, dây `#224/#225` rõ) → **0 cờ nhầm**.
  - Ghế trẻ em có trẻ đúng ghế: `CAB-L01` `img=7, ann=41/42` và `CAB-B01` `img=39, ann=255/256` → **0 cờ nhầm**.
- **Giới hạn đã nhận diện:**
  - `ghe_tre_khong_tre` chỉ đọc JSON nên không phân biệt được *ghế trẻ em thực sự trống* (4 ca hợp lệ ở `CAB-B01`: `img=10, 18, 37, 39`) với *trẻ ngồi trong ghế bị quên gán box* (`img=36, ann=237`); bắt buộc gắn mức `thap` và mở ảnh kiểm tay.
  - `seat_theo_hong` phụ thuộc 2 điểm hông `12, 13` không `outside=1` và nằm trọn trong vùng `so_do_ghe.json`; nếu hông nằm đúng biên hai ghế hoặc bị che mất tọa độ sẽ không quyết định tự động được.
  - `belt_khong_can_cu` chỉ kiểm tra trạng thái Visible của hai vai `(6, 7)`; nếu thực tế dây chỉ lộ ở vùng bụng dưới hoặc bị lóa sáng che mất một phần vai, vẫn cần người mở ảnh chốt `fastened` hay `unknown`.

### 3. Xác nhận trực quan cờ OMS trên `lo/CAB-B01` & ảnh cắt bằng chứng (`ket-qua/issue/`)
Đã chạy `src/xem.py oms lo/CAB-B01 <id>`, mở kiểm trực tiếp toàn bộ **14 cờ OMS** thuộc Bài 4 (4/4 cờ mức `cao`) và OMS nâng cao (10 cờ `tb`/`thap`), lưu **13 ảnh cắt** vào `ket-qua/issue/`:

| Ảnh (`img`) | Vị trí (`vi_tri`) | Quy tắc (`quy_tac`) | Mức | Quyết định | Ảnh cắt (`ket-qua/issue/`) | Ghi chú quan sát khi mở ảnh |
| --- | --- | --- | --- | --- | --- | --- |
| `23` | `ann=160` | `pose_dao_lr` | `cao` | `loi_that` | `ket-qua/issue/oms_23_ann160_pose_dao_lr.png` | Pose S2 đảo hoàn toàn L/R (`x(7)=391.1 >= x(6)=219.1`, `x(13)=359.5 >= x(12)=247.9`); cần đổi lại số điểm theo ảnh. |
| `26` | `ann=180` | `pose_occ_out` | `cao` | `loi_that` | `ket-qua/issue/oms_26_ann180_pose_occ_out.png` | Điểm `14` (gối R) ở S3 nằm sau lưng ghế trước, trong khung hình nhưng gán cả `occluded=1` và `outside=1`; sửa `outside=0`. |
| `28` | `ann=194` | `pose_thieu_scope` | `cao` | `loi_that` | `ket-qua/issue/oms_28_ann194_pose_thieu_scope.png` | Hành khách S4 bị vật lớn che toàn bộ thân, chỉ còn 5 điểm đầu (`1–5`) Visible nhưng `scope` trống; cần ghi `UNCERTAIN_SCOPE`. |
| `31` | `ann=206` | `thieu_pose` | `cao` | `loi_that` | `ket-qua/issue/oms_31_ann206_thieu_pose.png` | Person `#206` ở S3 hiện rõ người và dây `#207/#208` nhưng thiếu hoàn toàn 17 điểm pose; cần gán bổ sung skeleton. |
| `33` | `ann=219` | `belt_khong_can_cu` | `tb` | `loi_that` | `ket-qua/issue/oms_33_ann219_belt_khong_can_cu.png` | Vật đen che kín ngực và hai vai `(6, 7)` tại S5, không thấy dây an toàn nhưng gán `belt=fastened`; sửa `belt=unknown`. |
| `38` | `ann=246` | `seat_theo_hong` | `tb` | `loi_that` | `ket-qua/issue/oms_38_ann246_seat_theo_hong.png` | Người nghiêng đầu sang S4 nhưng hông `(958.8, 319.4)` và mặt nạ dây `#247/#248` thuộc S3; sửa `seat=S3`. |
| `15` | `ann=107;106` | `ghe_tre_lech` | `tb` | `loi_that` | `ket-qua/issue/oms_15_ann107_106_ghe_tre_lech.png` | Trẻ `#107` ngồi gọn trong `child_seat #106` (S4) nhưng gán nhầm `seat=S5`; sửa `seat=S4`. |
| `15` | `ann=107` | `seat_theo_hong` | `tb` | `loi_that` | `ket-qua/issue/oms_15_ann107_106_ghe_tre_lech.png` | Trùng nguyên nhân với `ghe_tre_lech`: hông trẻ `#107` ở `(638.2, 319.6)` thuộc S4, sửa `seat=S4` giải quyết cả hai cờ. |
| `3` | `ann=18` | `seat_theo_hong` | `tb` | `loi_that` | `ket-qua/issue/oms_03_ann18_seat_theo_hong.png` | Người `#18` ngồi giữa hàng sau (S4, dây `#19/#20` là S4, hông ở S4) nhưng gán `seat=S5` (gây trùng ghế với `#15`); sửa `seat=S4`. |
| `36` | `ann=237` | `ghe_tre_khong_tre` | `thap` | `loi_that` | `ket-qua/issue/oms_36_ann237_ghe_tre_thieu_tre.png` | Mở ảnh thấy rõ trẻ đang ngồi trong `child_seat #237` (S3) nhưng thiếu hẳn box `person age=child` và thiếu pose 17 điểm; cần gán bổ sung. |
| `10` | `ann=63` | `ghe_tre_khong_tre` | `thap` | `hop_le` | `ket-qua/issue/oms_10_ann63_ghe_tre_trong.png` | Mở ảnh xác nhận `child_seat #63` tại S3 thực sự trống; giữ nguyên. |
| `18` | `ann=128` | `ghe_tre_khong_tre` | `thap` | `hop_le` | `ket-qua/issue/oms_18_ann128_ghe_tre_trong.png` | Mở ảnh xác nhận `child_seat #128` tại S5 thực sự trống; giữ nguyên. |
| `37` | `ann=242` | `ghe_tre_khong_tre` | `thap` | `hop_le` | `ket-qua/issue/oms_37_ann242_ghe_tre_trong.png` | Mở ảnh xác nhận `child_seat #242` tại S4 thực sự trống; giữ nguyên. |
| `39` | `ann=257` | `ghe_tre_khong_tre` | `thap` | `hop_le` | `ket-qua/issue/oms_39_ann257_ghe_tre_trong.png` | Mở ảnh xác nhận `child_seat #257` tại S4 thực sự trống (ghế S3 đã có cặp `#255/#256` đầy đủ); giữ nguyên. |

- **Kiểm tay mẫu OMS ngoài cờ (2 ảnh sạch + 3 ảnh đối chứng):**
  - `oms_0001` (`img=1`): 2 người lớn S1/S2, box/dây/pose đều đúng chuẩn → **0 lỗi lọt**.
  - `oms_0020` (`img=20`): 3 người lớn S1/S2/S3 (`S2 not_fastened`) + 2 `item` S4/S5, nhãn khớp hình ảnh → **0 lỗi lọt**.
  - Bổ sung kiểm tra trực quan `oms_0024` (khoanh tay), `oms_0029` (`UNCERTAIN_SCOPE` hợp lệ), `oms_0034` (che chân thấy dây): đều hợp lệ và không bị cờ nhầm.
- Cập nhật danh sách thành viên & bảng phân công vào `TEAM.md` và chuẩn bị sẵn bảng CSV đối chiếu OMS để Nguyễn Thị Minh Trang tổng hợp vào `ket-qua/issue_list.csv`.

## Điều rút ra

Trường hợp tiêu biểu nhất cho nguyên tắc *"cờ của script chỉ là câu hỏi, người mở ảnh mới quyết định"* là nhóm 5 cờ `ghe_tre_khong_tre` (`muc=thap`) trên `lo/CAB-B01`. Về mặt metadata JSON, cả 5 ảnh (`img=10, 18, 36, 37, 39`) đều giống hệt nhau: có một box `child_seat` nhưng không có `person age=child` đi kèm. Nếu chỉ dựa vào script để tự động xóa hoặc tự động báo lỗi hàng loạt, ta sẽ sai 4/5 trường hợp (`img=10, 18, 37, 39` đều là ghế trẻ em trống hợp lệ). Chỉ khi dùng `xem.py oms` mở trực tiếp từng ảnh, mình mới phát hiện được đúng ca `img=36` (`ann=237`, ghế S3) thực sự có một em bé đang ngồi trong ghế trẻ em nhưng annotator bỏ sót cả box `person` lẫn skeleton pose — một dạng lỗi *thiếu đối tượng (false negative)* mà các quy tắc kiểm tra thuộc tính trên box hiện có hoàn toàn không thể bắt được. Vì vậy, cách xử lý đúng là giữ mức cảnh báo thấp (`thap`), buộc mở ảnh xác nhận từng ca, chỉ chuyển `img=36` sang `loi_that` để Annotator-OMS bổ sung `person (age=child, seat=S3, can_review=true)` kèm pose, còn 4 ảnh trống ghi nhận `hop_le`.
