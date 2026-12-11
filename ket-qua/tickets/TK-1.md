# TK-1 · lo4: Car bị co còn ~0,86 kích thước

- **Mã:** TK-1
- **Batch:** lo4
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-SIZE
- **Hiện tượng:** trung vị Car lo4 3,54 × 1,49 × 1,27 m, bằng 0,88 / 0,86 / 0,85 × trung vị 5 lô khác (4,04 × 1,74 × 1,50); 0 % Car nằm trong Bảng 4.3 (các lô khác 57 %).
- **Bằng chứng:** `batch_report.json` lo4 `batch_rule_size` (`car_ratio_vs_peers`) và `batch_rule_ecode` (E3 29 % box, các lô khác 1 %); `audit_log.csv` 3 dòng lo4 vòng 2 (E3, chinh): 47–58 % điểm xe nằm ngoài box. Phóng to Car ×1,14 / 1,17 / 1,17 thêm 112 % điểm ở lo4, chỉ 8 % ở lo3 và lo5.
- **Ví dụ:** s04f07 p6 (pp_id 156, 5 m): box dài 4,06 m, xe dài 4,46 m, nóc xe 1,79 m cao hơn đỉnh box 1,65 m. s05f09 p5 (pp_id 419), s04f27 p7 (pp_id 405).
- **Tác động:** 135/135 Car trong 50 m của lo4; Release nguyên bản thì mọi box Car cắt mất khoảng nửa đám điểm, sai kích thước khi huấn luyện và đo khoảng cách.
- **Đề nghị:** kiểm cấu hình kích thước/anchor Car của lượt chạy lo4 (Cyclist cùng lô không co, các lô khác không co); thêm kiểm tra trung vị kích thước theo class sau mỗi lượt xuất.
- **Đã làm:** `fix_lot.py --class Car --scale-l 1.140 --scale-w 1.168 --scale-h 1.174 --keep-base` → `ket-qua/lo4_fixed.json`. Sau sửa: 1,00 / 1,00 / 1,00 × lô khác, 54 % trong Bảng 4.3, E3 1 %, đáy − mặt đất giữ +0,09 m. Xác minh 2 box khác (s04f07 p4, s04f27 p12) OK. Còn lại: chưa xem camera.
