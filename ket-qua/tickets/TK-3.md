# TK-3 · lo1: Cyclist và Pedestrian lệch ~0,35 m theo +y

- **Mã:** TK-3
- **Batch:** lo1
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** L-XY
- **Hiện tượng:** trung vị lệch từ tâm box tới tâm đám điểm của Cyclist/Pedestrian lo1 là +0,35 m theo y; 80 % trong 69 box lệch > 0,2 m. Cyclist các lô khác lệch ≈ 0 (0,00; +0,02).
- **Bằng chứng:** `batch_report.json` lo1 `batch_rule_center`: Cyclist (−0,17; +0,23) so với các lô khác (0,00; +0,02), n = 64 (chỉ tính điểm trong box nên đánh giá thấp mức lệch). Car lo1 không lệch khác các lô khác. Cờ `L-Z` của lo1 (đáy Cyclist −1,18) nhiều khả năng là do mặt đất cao quanh box: đáy − mặt đất chỉ +0,21 m (các lô khác +0,12).
- **Ví dụ:** s01f29 p13 (Cyclist, pp_id 46, 937 điểm): lệch (−0,24; +0,42) m; s05f39 p24 (Cyclist, pp_id 658): (−0,05; +0,74) m; s01f29 p37 (Cyclist, pp_id 339): (−0,41; +0,19) m.
- **Tác động:** 69 Cyclist + 9 Pedestrian của lo1; box lệch khỏi người/xe đạp, IoU thấp, có thể chồng sang làn bên.
- **Đề nghị:** kiểm đầu hồi quy tâm cho lớp nhỏ (Cyclist/Pedestrian) của lượt chạy lo1; thêm luật lệch tâm có dấu theo class.
- **Đã làm:** `--class Cyclist --dx -0.09 --dy 0.37` rồi `--class Pedestrian --dx -0.17 --dy 0.39` → `ket-qua/lo1_fixed.json` (78 box, P4 làm thay P2, đã thống nhất). Sau sửa: lệch tâm Cyclist (−0,12; +0,02) m, Pedestrian (−0,16; +0,02), hết cờ L-XY. Xác minh s01f29 p7, s05f39 p4: điểm ngoài box giảm 70 → 61 % và 81 → 56 %, còn E2 lẻ. Còn lại: đáy − mặt đất Cyclist sau sửa +0,30 m (lô khác +0,12) sát ngưỡng; độ lệch z tâm box − tâm điểm (−0,01) cho thấy box không bị nâng, nên chưa sửa z.
