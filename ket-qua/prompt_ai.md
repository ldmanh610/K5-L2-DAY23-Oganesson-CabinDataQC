# Nhờ trợ lý AI viết quy tắc kiểm QC — Bài 3 (`dao_trai_phai`)

- **Nhóm:** Oganesson (`K5 - L2`)
- **Người phụ trách:** Tài | **Người kiểm chéo:** Hưng
- **Quy tắc chọn làm:** Kiểm tra đảo trái/phải theo ảnh trên Facial Landmark 50 điểm (`TODO-5` · mã `dao_trai_phai` trong `src/kiem_cabin.py`)

---

## 1. Prompt gửi trợ lý AI (đủ 4 phần)

> **Cam kết an toàn dữ liệu:** Không dán ảnh mặt, video hay dữ liệu định danh người tham gia vào trợ lý AI — chỉ cung cấp tên cột, hằng số từ guideline và vài dòng tọa độ giả danh hóa.

### Phần 1 · Dữ liệu vào
- Tệp `dms/frames.csv`: các cột `clip, frame, face_x1, face_y1, face_x2, face_y2, eye, mouth, head, gaze, can_review` (30 fps; số `frame` là số nguyên, khoảng `start-end` tính cả hai đầu).
- Tệp `dms/face_points.csv`: các cột `clip, frame, group, skeleton, point_id, x, y, occluded, outside` (đơn vị `x, y` tính bằng pixel; `occluded` và `outside` nhận `"0"` hoặc `"1"`; khi `outside == "1"`, `x` và `y` có thể để trống).
- Dữ liệu mẫu giả danh hóa (không chứa ảnh/video):
  ```csv
  clip,frame,group,skeleton,point_id,x,y,occluded,outside
  demo_01,10,F1,longmaytrai,0,540.4,296.0,0,0
  demo_01,10,F1,longmayphai,5,671.2,298.6,0,0
  demo_01,10,F1,mattrai,14,562.1,334.1,0,0
  demo_01,10,F1,matphai,22,672.3,333.8,0,0
  ```

### Phần 2 · Quy tắc (chép chuẩn từ guideline & `src/cabin_chuan.py`)
- Trái/phải của Facial Landmark 50 điểm **tính theo ảnh** (`x` nhỏ hơn nằm bên trái ảnh), không tính theo góc nhìn người lái:
  - `longmaytrai`: `point_id` `0..4` phải nằm bên trái `longmayphai`: `point_id` `5..9`.
  - `mattrai`: `point_id` `14..21` phải nằm bên trái `matphai`: `point_id` `22..29`.
- Chỉ xét các điểm dùng được: `x != ""` và `outside == "0"` (điểm `occluded == "1"` nhưng `outside == "0"` vẫn có tọa độ và vẫn được tính).
- Với mỗi `(clip, frame)`:
  - Nếu cả `mattrai` và `matphai` đều có ít nhất 1 điểm dùng được mà `mean_x(mattrai) >= mean_x(matphai)` → đánh dấu frame lỗi.
  - Hoặc nếu cả `longmaytrai` và `longmayphai` đều có ít nhất 1 điểm dùng được mà `mean_x(longmaytrai) >= mean_x(longmayphai)` → đánh dấu frame lỗi.
- Gộp các frame lỗi liền nhau trong cùng một clip thành đoạn `start-end` (tính cả hai đầu) bằng hàm `gop_frame()`.

### Phần 3 · Kết quả ra
- Ghi các dòng cờ vào bảng report 7 cột:
  `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`
- Với quy tắc này:
  - `phan = "dms"`
  - `doi_tuong = <mã clip>`
  - `vi_tri = "<start>-<end>"`
  - `quy_tac = "dao_trai_phai"`
  - `muc = "cao"`
  - `bai = "Bài 3"`
  - `chi_tiet`: ghi rõ cặp bị đảo (`mattrai>=matphai` và/hoặc `longmaytrai>=longmayphai`).

### Phần 4 · Ràng buộc
- Chỉ dùng thư viện chuẩn Python (`csv`, `collections`) và các hằng số/hàm có sẵn trong `src/cabin_chuan.py`, `src/kiem_cabin.py` (`SKELETON`, `diem_dung_duoc`, `gop_frame`, `flag`).
- Ngắn gọn (dưới 15 dòng cho riêng phần kiểm tra đảo trái/phải), không đọc ảnh hay video.

---

## 2. Đoạn code sau khi tích hợp & chỉnh sửa (trong `src/kiem_cabin.py`)

```python
diem = diem_dung_duoc(L, clip, f)  # lọc x != "" và outside == "0"
dao = []
for trai, phai in (("mattrai", "matphai"), ("longmaytrai", "longmayphai")):
    xs_t = [diem[i][0] for i in SKELETON[trai] if i in diem]
    xs_p = [diem[i][0] for i in SKELETON[phai] if i in diem]
    if xs_t and xs_p and (sum(xs_t) / len(xs_t)) >= (sum(xs_p) / len(xs_p)):
        dao.append(f"{trai}>={phai}")
if dao:
    loi["dao_trai_phai"][f] = "đảo trái/phải theo ảnh: " + ", ".join(dao)
```
*(Sau khi duyệt hết các frame của clip, gộp đoạn bằng `gop_frame(info.keys())` và gọi `flag("dms", clip, f"{s}-{e}", "dao_trai_phai", "cao", "Bài 3", info[s])`.)*

---

## 3. Kết quả chạy thử trước khi tin (5 ca SAI cố ý + 5 ca ĐÚNG hợp lệ)

Chạy kiểm chứng trực tiếp hàm `todo5_bai3_cau_truc` trên 10 bộ dữ liệu giả lập (50 điểm đủ 7 skeleton cho mỗi frame):

### A. Bộ 5 ca SAI cố ý — Kết quả: **5/5 cờ** (đạt 100%)

| Mã ca | Clip & Frame | Mô tả lỗi cố ý | Kỳ vọng | Kết quả script | Vị trí & chi tiết cờ |
|---|---|---|---:|---:|---|
| `S1` | `test_s1` (`10–12`) | Đảo toàn bộ `mattrai` (`x=695`) sang phải `matphai` (`x=585`) | 1 cờ | **1 cờ** | `10-12` · `đảo trái/phải theo ảnh: mattrai>=matphai` |
| `S2` | `test_s2` (`20–21`) | Mắt đúng, chỉ đảo `longmaytrai` (`x=700`) sang phải `longmayphai` (`x=560`) | 1 cờ | **1 cờ** | `20-21` · `đảo trái/phải theo ảnh: longmaytrai>=longmayphai` |
| `S3` | `test_s3` (`30`) | Đảo cả mắt và lông mày trong đúng 1 frame đơn lẻ | 1 cờ | **1 cờ** | `30-30` · `đảo trái/phải theo ảnh: mattrai>=matphai, longmaytrai>=longmayphai` |
| `S4` | `test_s4` (`40–42`) | Ca biên chồng khít `mean_x(mattrai) == mean_x(matphai) == 640.0` | 1 cờ | **1 cờ** | `40-42` · `đảo trái/phải theo ảnh: mattrai>=matphai` |
| `S5` | `test_s5` (`50–52`) | Có điểm `occluded=1, outside=0` (điểm 14, 15, 22) và mắt bị đảo | 1 cờ | **1 cờ** | `50-52` · `đảo trái/phải theo ảnh: mattrai>=matphai` |

### B. Bộ 5 ca ĐÚNG hợp lệ — Kết quả: **0/5 cờ** (đạt 100%)

| Mã ca | Clip & Frame | Mô tả trường hợp hợp lệ | Kỳ vọng | Kết quả script | Ghi chú |
|---|---|---|---:|---:|---|
| `D1` | `test_d1` (`0–5`) | Mặt nhìn thẳng chuẩn (`longmaytrai=560 < 700`, `mattrai=585 < 695`) | 0 cờ | **0 cờ** | Hợp lệ |
| `D2` | `test_d2` (`10–15`) | Quay đầu nhẹ làm khoảng cách `x` thu hẹp (`610 < 640`) | 0 cờ | **0 cờ** | Hợp lệ |
| `D3` | `test_d3` (`20–25`) | Đeo khẩu trang che môi (`point_id` 30–49 có `outside=1, x=""`), mắt/lông mày đúng | 0 cờ | **0 cờ** | Không lỗi `float("")`, không cờ nhầm |
| `D4` | `test_d4` (`30–35`) | Khuất hoàn toàn 1 bên mắt (`mattrai` `outside=1, x=""`), chỉ còn `matphai` | 0 cờ | **0 cờ** | Không chia cho 0, không cờ nhầm |
| `D5` | `test_d5` (`40–45`) | Có điểm `outside=1` mang tọa độ rác bị đảo, nhưng các điểm `outside=0` vẫn đúng | 0 cờ | **0 cờ** | Đã lọc đúng `outside == "0"` |

### C. Đối chiếu thêm trên lô luyện `luyen/CAB-L01`
- Chạy `python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv` và `python src/cham_report.py r_luyen.csv luyen/dap_an_CAB-L01.csv`:
  - `bat_buoc dms dao_trai_phai: 1/1` (bắt trúng `CAB-L01-004`, `cab_9002` đoạn `160-190`).
  - Không cờ nhầm ca khẩu trang hợp lệ (`CAB-L01-012`).

---

## 4. Những chỗ đã phải tự sửa lại trong code AI sinh ra

1. **Quên lọc `outside == "0"` và `x != ""`:** Bản nháp đầu AI ép trực tiếp `float(p["x"])` cho mọi dòng trong `face_points.csv`. Khi chạy ca `D3` (khẩu trang) và `D4` (khuất 1 bên mắt) bị lỗi `ValueError: could not convert string to float: ''`, còn ca `D5` bị cờ nhầm do lấy cả tọa độ rác của điểm `outside=1`. **Cách sửa:** dùng hàm `diem_dung_duoc(L, clip, f)` có sẵn để chỉ lấy điểm `x != ""` và `outside == "0"`.
2. **Dùng dấu `>` thay vì `>=`:** AI viết `mean_trai > mean_phai`, bỏ sót ca biên `S4` khi hai mắt bị chồng khít cùng tọa độ `x`. **Cách sửa:** đổi sang `>=` đúng theo quy tắc `x(trái) < x(phải)`.
3. **Báo cờ lẻ từng frame thay vì gộp đoạn:** AI gọi `flag(...)` ngay trong vòng lặp từng frame nên đoạn lỗi 31 frame (`cab_9002` `160-190`) bị xả thành 31 dòng cờ riêng lẻ. **Cách sửa:** gom các frame lỗi theo clip rồi dùng `gop_frame()` để xuất 1 dòng `160-190`.
4. **Sai tên mã quy tắc và thiếu kiểm tra danh sách rỗng:** AI tự đặt `quy_tac = "flipped_lr"` (không khớp bảng `QUY_TAC` trong `src/cham_report.py`) và không kiểm tra `if xs_t and xs_p` trước khi chia cho `len(...)`. **Cách sửa:** đổi đúng mã `"dao_trai_phai"`, cột `bai="Bài 3"`, và kiểm tra cả hai bên đều có điểm mới tính trung bình.
