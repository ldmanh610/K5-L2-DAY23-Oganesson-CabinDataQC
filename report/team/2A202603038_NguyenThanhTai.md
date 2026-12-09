# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603038
- **Họ và tên:** Nguyễn Thành Tài
- **Tên nhóm:** Oganesson (`K5 - L2`)

## Phần việc và bằng chứng

1. **Code bắt buộc `TODO-5` (`todo5_bai3_cau_truc`)** trong `src/kiem_cabin.py` (nhánh `feat/tai-dms-landmark`, commit `8b6af3a`):
   - Cài đặt đủ 4 kiểm tra cấu trúc Facial Landmark 50 điểm (Bài 3): `trung_point_id` (trùng ID trong cùng `group`), `thieu_skeleton` (thiếu hẳn 1 trong 7 skeleton trong `SKELETON`), `occ_va_out` (vừa `occluded=1` vừa `outside=1`), và `dao_trai_phai` (trái/phải tính theo ảnh với `mattrai < matphai` và `longmaytrai < longmayphai`), gộp đoạn bằng `gop_frame()`.
   - Kết quả kiểm chứng trên lô luyện `luyen/CAB-L01`: bắt trúng **3/3** lỗi bắt buộc Bài 3 (`CAB-L01-004`, `CAB-L01-007`, `CAB-L01-008`), **0 cờ nhầm** ca khẩu trang hợp lệ (`CAB-L01-012`, `outside=1`).
2. **Code nâng cao (+2,5đ) `tuychon_bai3_vi_tri`** trong `src/kiem_cabin.py` (commit `8b6af3a`):
   - Cài đặt 3 quy tắc vị trí Bài 3: `diem_ngoai_hop` (điểm ngoài hộp mặt), `nhay_diem` (tâm skeleton nhảy `> 10%` bề rộng mặt giữa 2 frame liền kề), và `thu_tu_doc` (mắt < mũi < miệng, mức `thap`, bỏ qua khi `head=up`).
   - Kết quả kiểm chứng trên `luyen/CAB-L01`: bắt trúng **2/2** lỗi điểm cộng Bài 3 (`CAB-L01-002`, `CAB-L01-011`), đạt **precision 100%** (0 cờ nhầm), `unittest` pass 8/8.
3. **Tài liệu quy tắc nhờ AI viết `ket-qua/prompt_ai.md`** (10đ, commit `8b6af3a`):
   - Soạn đủ prompt 4 phần bám sát guideline cho quy tắc `dao_trai_phai` (chỉ dùng schema và tọa độ giả danh hóa, không dán ảnh/video).
   - Chạy kiểm chứng thực tế trên 10 bộ dữ liệu tự tạo: **5/5 cờ** cho 5 ca sai cố ý (`S1`–`S5`) và **0/5 cờ** cho 5 ca đúng hợp lệ (`D1`–`D5`), kèm ghi nhận 4 lỗi đã tự sửa từ bản nháp code AI.
4. **Kiểm chéo & kiểm tay trên `lo/CAB-B01`:**
   - Kiểm chéo PR của **Hưng** (`TODO-3`, `TODO-4`, `tuychon_dms_mar_kich_ban`) và đối chiếu số liệu Ô 4 (`report/team/group_report.md`).
   - Mở ảnh kiểm tay 6 cờ DMS Bài 3 bằng `src/xem.py dms`, lưu ảnh vào `ket-qua/issue/dms_bai3_*.png` và kiểm 1 đoạn không bị cờ trên `lo/CAB-B01`; đã tổng hợp vào `ket-qua/issue_list.csv` với các mã **`I-020` đến `I-025`** (`I-020`: `cab_1002` `dao_trai_phai`, `I-021`: `cab_1005` `trung_point_id`, `I-022`: `cab_1006` `thieu_skeleton`, `I-023`: `cab_1006` `occ_va_out`, `I-024`: `cab_1001` `nhay_diem`, `I-025`: `cab_1007` `diem_ngoai_hop`).

## Điều rút ra

1. **Cờ dây chuyền và nguyên tắc hiểu gốc lỗi trước khi sửa:** Khi thử nghiệm quy tắc `nhay_diem` trên `CAB-L01`, script ban đầu báo nhầm thêm 2 cờ tại `cab_9002` (frame `160`, `191`) và `cab_9004` (frame `260–261`). Khi đối chiếu lại dữ liệu, nguyên nhân không phải lỗi nhảy điểm độc lập mà là hệ quả dây chuyền: ở `cab_9002` đoạn `160–190` bị đảo trái/phải (`dao_trai_phai`) nên tâm 4 skeleton đổi bên ~50% bề rộng mặt, còn ở `cab_9004` frame `260` điểm `12` bị đặt ra ngoài hộp mặt (`diem_ngoai_hop`) làm lệch tâm `songmui` 22%. Cách xử lý đúng là loại trừ các bước chuyển có liên quan đến `dao_trai_phai` và skeleton đang dính `diem_ngoai_hop` khỏi phép tính `nhay_diem`, giúp precision điểm cộng tăng từ 66,7% lên 100%.
2. **Giới hạn của quy tắc hình học và lỗi có thể bỏ lọt:** Quy tắc `thu_tu_doc` (mắt < mũi < miệng) rất dễ báo nhầm khi tài xế ngửa mặt (`head=up`) trước camera táp-lô góc thấp, nên chỉ đặt mức `thap` và miễn trừ `head=up` (nếu có cờ vẫn phải mở ảnh bằng `xem.py dms` xác nhận). Ngoài ra, script tự động có thể bỏ lọt các lỗi đặt lệch nhẹ từng điểm mốc vẫn nằm trong hộp mặt và dịch chuyển dưới 10% bề rộng mặt — vì vậy luôn cần lấy thêm mẫu ngoài cờ để kiểm tay bằng mắt trước khi chốt lô.
