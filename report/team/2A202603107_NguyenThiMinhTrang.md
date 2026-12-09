# Báo cáo cá nhân · Day 23

- MSSV: 2A202603107
- Họ và tên: Nguyễn Thị Minh Trang
- Tên nhóm: Oganesson

## Phần việc và bằng chứng

Phụ trách **Hồ sơ & Điều phối Issue List**: `TODO-1` kiểm phiếu đồng ý, `TODO-2` chia tập & ma trận phủ, và quy tắc nâng cao `tuychon_danh_tinh_nang_cao`.

- Nhánh/commit: `feat/trang-hoso` · `0ec2307 Implement TODO-1/2 ho so va danh tinh nang cao`.
- Đã bỏ `hoso_thieu_phieu_co_ban` khỏi `main()` sau khi thay bằng `todo1_hoso_phieu`; synthetic (`source=synth`) không bị đòi phiếu.
- TODO-1 bắt: thiếu `consent_id`, `consent_id` không tồn tại, phiếu sai `person_id`, phiếu thiếu tick / `nguoi_tick=nhan_vien` / `trang_thai != hieu_luc`.
- TODO-2 bắt: `synth_trong_test`, `ro_ri_nguoi` theo `person_id`, và ô ma trận `(phu_kien × light)` thiếu clip thật.
- Nâng cao: `danh_tinh_ten_nang_cao`, `danh_tinh_gps_nang_cao`, `danh_tinh_bien_so`; đã chỉnh `hoso_danh_tinh_co_ban` để không cờ `"GPS tắt"` khi không có toạ độ.

Kiểm chứng:

- `python -m unittest discover tests` → **8/8 pass**.
- `python src/kiem_cabin.py luyen/CAB-L01 --out r_luyen.csv` + `python src/cham_report.py ...` → **precision bắt buộc 100%**, phần hồ sơ bắt buộc trúng đủ (`ten_that`, `gps`, `thieu_phieu`, `phieu_da_rut`, `phieu_thieu_muc`, `synth_trong_test`, `ro_ri_nguoi`, `o_thieu`); recall tổng còn thấp vì TODO-3→TODO-7 của nhóm khác chưa merge.
- Chạy thử phần hồ sơ trên `lo/CAB-B01` thấy các nhóm cờ chính: phiếu không hợp lệ (`da_rut`, `nguoi_tick=nhan_vien`, thiếu tick), `phieu_sai_nguoi`, `thieu_phieu`, `synth_trong_test`, `ro_ri_nguoi`, `o_thieu`, và 3 cờ danh tính nâng cao.
- Đã kiểm chéo nhánh `feat/manhdo-oms-mask` (TODO-6): unittest pass, `CAB-L01` không cờ nhầm Bài 2, `CAB-B01` ra 3 cờ mask khớp `issue_manhdo.csv`; chỉ lưu ý 2 nhánh skip bảo thủ `vai_bi_che` / `mask_cua_nguoi_ghe_khac`.
- Đã chuẩn bị nháp `issue_list` local từ phần DMS của Tài, phần OMS mask của Mạnh Đỗ và cờ hồ sơ `CAB-B01`; sẽ đối chiếu lại với `ket-qua/report_CAB-B01.csv` sau khi nhóm merge đủ TODO.

## Điều rút ra

Một cờ tiêu biểu cần kiểm tay: `phieu_khong_hop_le` với `C045: nguoi_tick=nhan_vien` trên `CAB-B01`. Script chỉ thấy phiếu bị tick sẵn/không tự nguyện; phải mở `phieu_dong_y.csv` dòng `C045` và các dòng `manifest.csv` dùng `consent_id=C045` để quyết `loi_that` (phiếu không tự nguyện → tạm giữ/xin lại phiếu) hay `hop_le`, rồi ghi bằng chứng dạng `phieu_dong_y.csv · C045 · cột nguoi_tick` vào `issue_list.csv`.

Còn lại sau merge: gom `ket-qua/issue_list.csv` (5–6 cờ hồ sơ + 5 dòng ngoài cờ), kiểm chéo với Mạnh Đỗ, và cập nhật kết quả cuối vào báo cáo này.
