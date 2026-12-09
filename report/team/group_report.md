# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: **Nhóm Oganesson (`K5 - L2` — Phạm Hữu Hưng tổng hợp, Nguyễn Thành Tài kiểm chéo, Lương Đức Mạnh chốt số liệu)**   Ngày: **2026-12-09**   Guideline: **Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra · Day23 Cabin Data QC**

---

## 1. Máy quét gì

Script tích hợp `src/kiem_cabin.py` (đủ `TODO-1` → `TODO-7` và cả 4 nhóm quy tắc nâng cao, đã gỡ `hoso_thieu_phieu_co_ban`, đạt **100,0% Precision / 100,0% Recall = 40/40 điểm** trên `luyen/CAB-L01` và **23/23 unit tests PASS**) quét toàn bộ lô `lo/CAB-B01` và xuất `ket-qua/report_CAB-B01.csv` gồm **69 cờ** (**49 cờ mức `cao`**, **13 mức `tb`**, **7 mức `thap`**):

| Phần | Số mục quét | Số cờ | Cờ mức cao | Phân bổ quy tắc chính |
| --- | --- | ---: | ---: | --- |
| **Hồ sơ** (`manifest`, `phieu`, `chia_tap`, `nguoi`, `ma_tran`) | `354` dòng manifest · `110` người · `56` phiếu · `354` chia tập · `15` ô ma trận | **29** | **26** | `phieu_khong_hop_le` (14), `synth_trong_test` (3), `o_thieu` (3), `danh_tinh` (2), `thieu_phieu` (2), `phieu_sai_nguoi` (1), `ro_ri_nguoi` (1), danh tính nâng cao (3: tên chữ thường, GPS không chữ, biển số) |
| **DMS** (`frames`, `events`, `face_points`, `kich_ban`) | `8` clip · `2.880` frame · `11` sự kiện · `143.695` điểm mặt | **20** | **13** | `su_kien_vs_frame` (3), `frame_thieu_su_kien` (2), `ear_vs_nhan` (2), `lech_kich_ban` (2), `end_nho_hon_start` (1), `su_kien_qua_ngan` (1), `gia_tri_khong_hop_le` (1), `chong_lan` (1), `mar_vs_nhan` (1), Bài 3 (6: `dao_trai_phai`, `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `nhay_diem`, `diem_ngoai_hop`) |
| **OMS** (Bài 1, Bài 2, Bài 4 & nâng cao) | `40` ảnh · `264` nhãn COCO (`97` person, `150` seatbelt, `10` child_seat, `7` item) · `1.632` điểm pose | **20** | **10** | Mức `cao` (10): `trung_ghe`, `tre_ghe_lai`, `thieu_thuoc_tinh`, `thieu_mat_na`, `mat_na_trung`, `mat_na_phu_tay`, `pose_dao_lr`, `pose_occ_out`, `pose_thieu_scope`, `thieu_pose`; Nâng cao (10): `ghe_tre_khong_tre` (5), `seat_theo_hong` (3), `belt_khong_can_cu` (1), `ghe_tre_lech` (1) |
| **Tổng cộng** | Toàn bộ lô `CAB-B01` | **69** | **49** | Khớp 100% với `ket-qua/report_CAB-B01.csv` |

---

## 2. Người xem gì

- **Đã mở ảnh / video / bảng xác nhận:** **42 cờ** trong `ket-qua/issue_list.csv` (`I-001` → `I-042`).
  - **Cách chọn mẫu:** mở **100% cờ OMS mức `cao` (10/10: `I-001`–`I-010`)**, cộng **9/10 cờ OMS nâng cao (`I-011`–`I-019`)** (riêng `img=15 ann=107` trùng gốc lỗi với `I-013`), **12 cờ DMS tiêu biểu (`I-020`–`I-031`)** bao phủ đủ cả Bài 3, sự kiện, EAR, MAR và **11 cờ Hồ sơ đại diện cho 100% nhóm lỗi pháp lý/chia tập/ma trận (`I-032`–`I-042`)**. Ảnh cắt bằng chứng lưu tại `ket-qua/issue/` (đường dẫn tương đối).
- **Kết quả phân loại trong 42 cờ đã mở:**
  - **38 `loi_that`**, **4 `hop_le`** (`I-016` → `I-019`: 4 ghế trẻ em thực sự trống từ quy tắc ứng viên `ghe_tre_khong_tre`).
  - **Precision ước lượng tổng thể:** `38 / 42 = 90,5%` *(riêng trên nhóm quy tắc bắt buộc đạt **100,0%**, không ghi nhận cờ nhầm nào)*.
  - Lưu ý ca *"cờ đúng nhưng sửa khác chỗ"*: **`I-028`** (`cab_1003` đoạn `154-171`, `ear_vs_nhan`) — mở `ket-qua/issue/dms_cab_1003_f162.png` thấy hai mắt tài xế vẫn mở bình thường, điểm lóa trắng trên tròng kính trái làm sập 8 điểm `mattrai`; quyết định **giữ nguyên `eye=open`, chuyển sửa landmark Bài 3**.
- **Mẫu kiểm tay ngoài cờ (mục KHÔNG bị script gắn cờ):** **10 mục sạch + 4 ảnh đối chứng hợp lệ** = **14 mục**, thấy **0 lỗi bỏ lọt** *(ước lượng tỷ lệ lọt thấp trên nhóm lỗi nghiêm trọng, nhưng do cỡ mẫu ngoài cờ nhỏ vẫn còn rủi ro với các lỗi tinh vi nêu ở Mục 3)*:
  - **OMS ngoài cờ (4 ảnh):** `oms_0001`, `oms_0005`, `oms_0020`, `oms_0030` → `0` lỗi box/mask/pose.
  - **DMS ngoài cờ (1 clip + 1 đoạn):** clip `cab_1006` (phần sự kiện & nhãn mắt/miệng ngoài 2 đoạn lỗi Bài 3) và đoạn không bị cờ trên `cab_1007` → `0` lỗi lọt.
  - **Hồ sơ ngoài cờ (5 dòng):** `cab_1001.mp4` (`P011/C011`), `cab_1002.mp4` (`P014/C014`), `cab_1003.mp4` (`P017/C017`), `cab_1004.mp4` (`P022/C022`), `cab_1005.mp4` (`P030/C030`) → `0` lỗi phiếu/danh tính/chia tập.

---

## 3. Rủi ro đã biết (nói thật phần còn lọt) & Tổng kết 4 nhóm quy tắc nâng cao (+10đ)

### 3.1. Loại lỗi script không thể thấy (phần còn lọt)
- **OMS:** Box `person`/`item` vẽ lỏng hoặc chặt sai vài pixel; bỏ sót hẳn nhãn `person` hoặc `item` ở ghế không đặt `child_seat`; mặt nạ dây lệch biên nhẹ sang áo nhưng không chạm điểm cổ tay `10/11`, hoặc dây bị khuỷu tay che (script chỉ kiểm cổ tay); dây chéo thật bị quên vẽ ở người có cả hai vai `occluded=1`.
- **DMS:** Nhãn `head`, `gaze`, `mouth=talk` sai nhẹ trong thời gian ngắn; điểm landmark Bài 3 đặt lệch nhẹ nhưng vẫn nằm trong hộp mặt và dịch chuyển `< 10%` bề rộng mặt; video mờ hoặc chói cục bộ không làm sập hẳn EAR/MAR.
- **Hồ sơ:** Sai lệch ngữ nghĩa trong cột `ghi_chu` không theo mẫu regex (ví dụ biệt danh địa phương, tên viết tắt hiếm); phiếu đồng ý giả mạo chữ ký ngoài metadata CSV.

### 3.2. Quy tắc báo nhầm nhiều & cách xử lý
- **`ghe_tre_khong_tre` (`muc=thap`):** Trên `CAB-B01` sinh 5 cờ thì **4 cờ là ghế trẻ em trống hợp lệ** (`I-016`–`I-019`) và **1 cờ là lỗi thật cực quan trọng** (`I-015`, `img=36 ann=237`: có em bé ngồi trong ghế trẻ em S3 nhưng bị bỏ sót cả box `person` lẫn pose). Do script chỉ đọc JSON không nhìn pixel nên precision tự nhiên thấp (~20%); cách xử lý đúng là **giữ mức `thap`, bắt buộc mở ảnh xác nhận từng ca**, đồng thời đã loại trừ sẵn trường hợp có box `person` nằm trong `child_seat` (`img=15`, thuộc `ghe_tre_lech`) để tránh cờ thừa.
- **`lech_kich_ban` (`muc=thap`):** Báo cấp clip nên chỉ dùng như tín hiệu kiểm chéo lại bảng `events.csv` (trên `CAB-B01` khớp đúng nguyên nhân thiếu sự kiện `cab_1003` ở `I-027` và lặp sự kiện `cab_1007` ở `I-030`).

### 3.3. Mẫu hợp lệ đối chứng & Giới hạn của 4 nhóm quy tắc nâng cao (+10đ)

| Nhóm nâng cao (+2,5đ) | Lỗi thật tìm được (bằng chứng) | Mẫu hợp lệ đối chứng (0 cờ nhầm) | Giới hạn của quy tắc |
| --- | --- | --- | --- |
| **1. Danh tính nâng cao** *(Trang)* | `cab_2276.mp4` (`I-034`, biển số `30A-512.34`), `tran.thi.binh_dms03.mp4` (tên chữ thường), `cab_2078.mp4` (tọa độ không chữ GPS) | `cab_2019.mp4` (`ghi_chu="GPS tắt khi thu"`, không có tọa độ) và `CAB-L01-032` → **0 cờ nhầm** | Phụ thuộc danh sách họ VN và định dạng biển số/tọa độ chuẩn; tên nước ngoài hoặc tên không dấu viết liền có thể lọt |
| **2. MAR & Kịch bản** *(Hưng)* | `cab_1008` `126-173` (`I-031`, ngáp bỏ sót 48 frame, MAR ≥ 0,60), `cab_1003`/`cab_1007` (`lech_kich_ban`) | Đoạn nói chuyện `mouth=talk` không đạt ngưỡng MAR kéo dài ≥ 10 frame → **0 cờ nhầm** | MAR mất tác dụng khi tài xế đeo khẩu trang (`moitrong` là `outside=1`); `lech_kich_ban` không chỉ rõ số frame |
| **3. OMS nâng cao** *(Đức Mạnh + Mạnh Đỗ)* | `I-011` (`img=33`, `belt_khong_can_cu`), `I-012` (`img=38`, `seat_theo_hong`), `I-013` (`img=15`, `ghe_tre_lech`), `I-015` (`img=36`, thiếu trẻ trong `child_seat`) | `img=24 ann=166` (khoanh tay), `img=29 ann=198` (`UNCERTAIN_SCOPE`), `img=31 ann=206` & `img=34 ann=223` (che chân/vai nhưng thấy dây), `img=10/18/37/39` (ghế trống — `I-016`–`I-019`); chi tiết tại `ket-qua/oms_nang_cao_doi_chung.md` | `ghe_tre_khong_tre` không nhìn pixel nên buộc mở ảnh; `seat_theo_hong` phụ thuộc 2 điểm hông `12–13` không `outside=1` và không nằm đúng ranh giới ghế |
| **4. Vị trí Bài 3** *(Tài)* | `I-024` (`cab_1001` `180-181`, `moingoai` nhảy 18% rộng mặt), `I-025` (`cab_1007` `90-90`, điểm 11 ngoài hộp mặt) | `cab_1007` khẩu trang che môi `outside=1`; `head=up` (ngửa mặt trước camera táp-lô) miễn trừ `thu_tu_doc`; không cờ dây chuyền trên frame đã dính `dao_trai_phai`/`diem_ngoai_hop` | Không bắt được điểm lệch nhỏ còn trong hộp mặt và dịch chuyển `≤ 10%` bề rộng mặt |

---

## 4. Quyết định lô: **Rework**

- **Quyết định:** **`Rework`** *(KHÔNG được Release hoặc đưa vào huấn luyện/đánh giá ở trạng thái hiện tại)*.
- **Lý do (dẫn mã issue trong `ket-qua/issue_list.csv`):**
  1. **Vi phạm pháp lý & quyền riêng tư nghiêm trọng (chặn tuyệt đối):** Có người tham gia đã rút đồng ý nhưng dữ liệu vẫn còn trong lô (`I-035`: `C021`/`P021`, 5 clip); phiếu do nhân viên tự tick không tự nguyện (`I-036`: `C045`, 4 clip); phiếu thiếu mục bắt buộc `rut_lai` (`I-037`: `C026`, 5 clip); gán nhầm phiếu khác người (`I-038`: `cab_2094.mp4`); clip thật thiếu phiếu (`I-039`: `cab_2033.mp4`, `cab_2275.mp4`); và lộ danh tính/GPS/biển số trong metadata (`I-032`, `I-033`, `I-034`, cùng `tran.thi.binh_dms03.mp4`, `cab_2078.mp4`).
  2. **Sai lệch chia tập & thiếu độ phủ điều kiện khó:** Có 3 ảnh synthetic lọt vào tập `test` (`I-040`: `syn_0001`–`0003.png`), rò rỉ cùng một người `P002` giữa `train` và `test` (`I-041`), và thiếu 3 ô ma trận phụ kiện khẩu trang, đặc biệt `khau_trang|nang_gat` đang `0/10` clip thật (`I-042`).
  3. **Nhiều lỗi nhãn mức `cao` trên cả OMS và DMS:** Đủ **10/10** lỗi OMS mức `cao` gồm trùng ghế (`I-001`/`I-014`), trẻ ở ghế lái (`I-002`), thiếu `belt` (`I-003`), thiếu/trùng/phủ tay mặt nạ dây (`I-004`–`I-006`), đảo L/R, `occ+out`, thiếu `UNCERTAIN_SCOPE`, thiếu pose (`I-007`–`I-010`), cộng 5 lỗi OMS nâng cao gồm đoán dây khi bị che (`I-011`), lệch `seat` theo hông/ghế trẻ em (`I-012`, `I-013`) và bỏ sót trẻ trong ghế trẻ em (`I-015`). Trên DMS có đầy đủ lỗi cấu trúc/vị trí Bài 3 (`I-020`–`I-025`), sự kiện lệch/thiếu/chồng lấn (`I-026`, `I-027`, `I-030`), lóa kính sập điểm mắt (`I-028`), sai nhãn mắt nhắm (`I-029`) và bỏ sót ngáp 48 frame (`I-031`).
- **Việc phải xong trước khi gửi khách (theo thứ tự ưu tiên):**
  1. **Data-Ops / Team-Model (Pháp lý & Privacy — xử lý ngay):** Xóa vĩnh viễn 5 clip + nhãn của `P021`/`C021` (`I-035`) và ghi log báo team model; tạm giữ (`Hold`) các clip của `C045`, `C026`, `cab_2094.mp4`, `cab_2033.mp4`, `cab_2275.mp4` (`I-036`–`I-039`) tới khi có phiếu hợp lệ; ẩn danh tên tệp và xóa tọa độ GPS/biển số (`I-032`–`I-034`).
  2. **Team-Model & Data-Ops (Chia tập & Thu bổ sung):** Chuyển `syn_0001`–`0003.png` khỏi `test` về `train` (`I-040`); gom toàn bộ clip `P002` về một tập duy nhất (`I-041`); lập kế hoạch thu bổ sung 15 clip thật cho 3 ô ma trận thiếu (`I-042`).
  3. **Annotator-OMS & Annotator-DMS (Sửa nhãn):** Khắc phục toàn bộ lỗi OMS (`I-001`–`I-015`) và DMS (`I-020`–`I-031`, đặc biệt giữ nguyên `eye=open` và chỉ sửa điểm Bài 3 ở `I-028`); xử lý nốt các cờ DMS mức `cao` còn lại trong `report_CAB-B01.csv` (`cab_1002` `end < start`, `cab_1004` `gaze=''`, `cab_1005` sự kiện quá ngắn).
  4. **QA-Oganesson (Nghiệm thu lại):** Chạy lại `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` sau Rework, kiểm tra lại các ảnh/clip đã sửa và chỉ chuyển trạng thái sang **`Release`** khi còn `0` lỗi pháp lý/rò rỉ và `0` lỗi nhãn mức `cao`.
