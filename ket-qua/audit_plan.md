# Kế hoạch kiểm định · Nhóm N01

Viết trước khi đo số liệu 6 lô. Người viết: P1.

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- H1 (L-Z): Một lô có lỗi cả lô về độ cao trên một class khi class đó có n ≥ 8 và trung vị đáy box (z − h/2) lệch mốc README quá 0,3 m (Car −1,74 · Truck −1,65 · Bus −1,73 · Cyclist −1,56 · Pedestrian −1,46), đồng thời lệch hơn trung vị cùng class của 5 lô còn lại quá 0,1 m. Bác bỏ nếu |trung vị − mốc| ≤ 0,3 m, hoặc n < 8, hoặc độ lệch nằm trong 0,1 m so với trung vị các lô kia (lệch giống nhau thì ghi lỗi model, không gọi L-Z riêng của lô).
- H2 (L-SIZE): Một lô có lỗi cả lô về kích thước trên một class khi n ≥ 8 và (trung vị dài, rộng hoặc cao nằm ngoài Bảng 4.3, hoặc dưới 85% box của class nằm trong Bảng 4.3), đồng thời tỉ lệ trong bảng thấp hơn các lô còn lại rõ rệt. Bác bỏ nếu trung vị nằm trong Bảng 4.3 và ít nhất 85% box của class nằm trong bảng.
- H3 (L-XY): Một lô có lỗi cả lô về vị trí mặt bằng khi n ≥ 8 và trung vị khoảng cách ngang giữa tâm box và tâm các điểm LiDAR trong box > 0,3 m, đồng thời lớn hơn trung vị cùng class của các lô còn lại. Bác bỏ nếu trung vị khoảng cách đó ≤ 0,3 m hoặc n < 8.
- H4 (L-YAW): Một lô có lỗi cả lô về hướng khi tỉ lệ Cyclist lệch yaw > 135° so với Car gần nhất trong 8 m cao hơn trung vị các lô còn lại ít nhất 30 điểm phần trăm và class có n ≥ 8. Đây chỉ là dấu hiệu. Bác bỏ nếu mức chênh dưới 30 điểm phần trăm, hoặc n < 8, hoặc camera của ít nhất 2 box không xác nhận xe/người quay ngược.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (z − h/2) | Car, Truck, Bus, Cyclist, Pedestrian | Mốc đáy README và trung vị 5 lô còn lại | Lệch mốc > 0,3 m và lệch các lô khác > 0,1 m, n ≥ 8 |
| Trung vị dài, rộng, cao và tỉ lệ box trong Bảng 4.3 | cùng 5 class | Bảng 4.3 và tỉ lệ của các lô khác | Trung vị ra ngoài bảng hoặc tỉ lệ trong bảng < 0,85, n ≥ 8 |
| Trung vị khoảng cách tâm box tới tâm điểm trong box | cùng 5 class | 0,3 m và các lô khác | Trung vị > 0,3 m, n ≥ 8 |
| Tỉ lệ Cyclist yaw lệch > 135° so với Car trong 8 m | Cyclist | Tỉ lệ các lô khác, rồi camera ≥ 2 box | Chênh ≥ 30 điểm phần trăm, n ≥ 8 |
| Tỉ lệ box bị cảnh báo theo mã E1–E8 | cùng 5 class | Tỉ lệ cùng mã ở các lô khác | Một mã chiếm rõ hơn các lô khác trên cùng class |

Chỉ tính box trong bán kính ngang 50 m. Script chưa có đủ luật thì P1 vẫn tính các trung vị này trước khi kết luận.

## 3. Ngân sách 40 lần mở box

T1 đo một frame Day 24, không mở box của 6 lô hôm nay, nên cột T1 = 0. Vòng 2 mở tối đa 3 box để xác nhận lỗi cả lô. Vòng 3 mở ít nhất 2 box khác để xác minh sau sửa. lo5 và lo6 giữ thêm dự phòng vì P1 xác minh lo5 và sửa lo6.

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 3 | 2 | 1 | 6 |
| lo2 | 0 | 3 | 2 | 1 | 6 |
| lo3 | 0 | 3 | 2 | 1 | 6 |
| lo4 | 0 | 3 | 2 | 1 | 6 |
| lo5 | 0 | 3 | 2 | 2 | 7 |
| lo6 | 0 | 3 | 2 | 2 | 7 |
| **Cộng** | 0 | 18 | 12 | 8 | **40** |

Cách rút box: với lô script gắn cờ, mở tối đa 3 box có cờ nặng nhất (ưu tiên class bị gắn L-*, trong 50 m). Sau khi sửa, mở ít nhất 2 box khác cùng class, chưa ai mở. Lô không có cờ vẫn mở 2 box ngẫu nhiên ở vòng 3 để tránh bỏ sót. Cyclist nghi L-YAW thì xem ảnh camera ít nhất 2 lần trước khi kết luận. Mỗi lần mở ghi `opened=Y`, reviewer là mã vai.

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một lô: mở tối đa 3 box, xem góc nhìn bên và camera để xác nhận trước khi sửa cả lô.
- Coi lô không có lỗi cả lô khi mọi class có n ≥ 8 đều không vượt ngưỡng mục 2, hoặc độ lệch giống các lô khác của cùng model. Vẫn mở 2 box ngẫu nhiên để tránh bỏ sót.
- Kết luận là lỗi cả lô khi một class n ≥ 8 vượt ngưỡng, lệch rõ hơn các lô còn lại, và các box đã mở cùng một hướng lỗi. Lỗi lẻ (thiếu box, box ma) ghi phiếu, không gọi cả lô hỏng.
- Phép sửa làm chỉ số xấu hơn thì hoàn tác. Cùng một lệch trên nhiều lô thì ghi lỗi model và lô vẫn Release. Sau sửa vẫn còn lỗi cả lô thì Rework. Bằng chứng mỏng hoặc mẫu nhỏ thì Hold. Còn lại Release. Hold và Rework ghi `root_cause` là một trong `nhãn`, `model`, `cảm biến`, `quy trình`.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 15:20: thêm giả thuyết theo từng lô (P4) vì số liệu tổng hợp của script starter đã chỉ ra hướng cụ thể; ngưỡng, ngân sách và luật quyết định ở mục 1–4 giữ nguyên.
  - lo4 · Car · `L-SIZE` (co còn ~0,8): trung vị Car 3,54 × 1,49 × 1,27 m so với 4,42 × 1,80 × 1,55 m, 0 % Car trong Bảng 4.3. Bác bỏ nếu tỉ lệ dài/rộng/cao so với trung vị các lô khác đều ≥ 0,92 hoặc ≥ 85 % Car trong Bảng 4.3.
  - lo6 · mọi class · `L-Z` (nâng ~+0,5 m): đáy Car −1,23 so với mốc −1,74, các class khác cũng cao hơn khoảng 0,5 m. Bác bỏ nếu trung vị (đáy − `ground_z`) của Car lệch khỏi các lô khác ≤ 0,1 m.
  - lo1 · Cyclist (n = 69), Pedestrian (n = 9) · có thể `L-Z` cục bộ: đáy cao hơn mốc khoảng 0,4 m, Car bình thường. Bác bỏ nếu đáy Cyclist lo1 lệch khỏi trung vị Cyclist các lô khác ≤ 0,1 m (khi đó là lỗi model). Pedestrian n = 9 chỉ dùng làm bằng chứng phụ.
  - lo2 · Cyclist · có thể `L-SIZE`: cao 1,48 m, chỉ 53 % trong Bảng 4.3. Bác bỏ nếu tỉ lệ trong bảng không thấp hơn các lô khác rõ rệt (chênh < 15 điểm %).
  - lo3, lo5 · có thể `L-YAW`/`L-XY`: kích thước và độ cao trông sạch, nhưng starter chưa đo hướng và vị trí. Bác bỏ theo H3, H4 ở mục 1.
  - Cờ `L-Z` của starter trên lo3 có thể là báo nhầm vì đáy lo3 khớp mốc README; xác nhận bằng H1 (lệch so với các lô khác) và ghi vào `script_note.md`.
