# Báo cáo cá nhân · Day 23

- MSSV: `2A202603087`
- Họ và tên: Phạm Hữu Hưng
- Tên nhóm: Oganesson · K5 - L2

## Phần việc và bằng chứng

- Hoàn thành `TODO-3` và `TODO-4` trong `src/kiem_cabin.py` trên nhánh `feat/hung-dms-events-ear`, gồm đối chiếu hai chiều sự kiện với nhãn frame, kiểm tra nhãn ngoài `GIA_TRI`, phát hiện sự kiện chồng lấn và đối chiếu EAR theo trung vị từng clip.
- Bổ sung quy tắc điểm cộng `tuychon_dms_mar_kich_ban` để bắt lỗi bỏ sót ngáp qua MAR và lệch số sự kiện so với `kich_ban.csv`.
- Kiểm thử sau khi gộp đủ 5 nhánh trên `main`: đạt 100% recall và 100% precision phần bắt buộc trên `CAB-L01` với 40/40 điểm script, pass 23/23 unit tests và khớp 100% với `ket-qua/report_CAB-B01.csv`.
- Mở biểu đồ EAR/MAR và ảnh frame trên `CAB-B01` để xác nhận 6 cờ DMS từ `I-026` đến `I-031` trong `ket-qua/issue_list.csv`, lưu ảnh bằng chứng tại `ket-qua/issue/` gồm `dms_cab_1001_ear.png`, `dms_cab_1003_ear.png`, `dms_cab_1003_f162.png`, `dms_cab_1004_f100.png`, `dms_cab_1007_ear.png`, `dms_cab_1008_f150.png`.
- Kiểm tra thêm 1 clip DMS không bị cờ là `cab_1006` với 0 lỗi bỏ lọt về sự kiện hay nhãn mắt, miệng; kiểm chéo nhánh `feat/tai-dms-landmark` và đối chiếu số liệu hoàn thiện Ô 4 trong `report/team/group_report.md`.

## Điều rút ra

Cờ `ear_vs_nhan` trên `cab_1003` đoạn `154-171` cho thấy lý do không được sửa nhãn tự động theo báo cáo. Script gắn cờ vì `eye=open` nhưng EAR mắt trái tụt sâu dưới 45% trung vị clip. Khi mở `ket-qua/issue/dms_cab_1003_f162.png`, cả hai mắt tài xế vẫn mở bình thường, còn tròng kính trái bị điểm lóa trắng làm sập 8 điểm landmark `mattrai`. Trường hợp này phải giữ nguyên nhãn `eye=open` và chuyển về sửa lại điểm Bài 3. Ngược lại, trên `cab_1004` đoạn `92-109`, ảnh `ket-qua/issue/dms_cab_1004_f100.png` cho thấy hai mắt nhắm kín thật nên cần sửa nhãn thành `eye=closed`. Nhờ kiểm tay trước khi quyết định, nhóm tránh sửa nhầm dữ liệu đúng.
