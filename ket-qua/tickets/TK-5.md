# TK-5 · lo3: box lẻ — box ma trên xe thu dữ liệu và box nổi

- **Mã:** TK-5
- **Batch:** lo3
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E6, E2
- **Hiện tượng:** 2/2 box ngẫu nhiên (seed) mở ở vòng 3 có lỗi lẻ khác nhau; script không thấy lỗi cả lô ở lo3 (kích thước, đáy, lệch tâm khớp các lô khác).
- **Bằng chứng:** `audit_log.csv` 2 dòng lo3 vòng 3. Cờ `L-Z` của starter trên lo3 là báo nhầm (chỉ 7 Pedestrian), xem `script_note.md`.
- **Ví dụ:** s01f33 p8 (Car): cách LiDAR 1,2 m, chỉ 237 điểm trải 1,46 × 0,17 m, nghi box trên chính xe thu dữ liệu (E6). s01f33 p21 (Car): đáy cao hơn mặt đất 0,89 m, đám điểm 3,2 × 3,0 × 2,4 m không giống xe (E2, nghi E4/E6).
- **Tác động:** box lẻ; T1 (s01f14 pp_id 14, Car cách 0,4 m) cho thấy box quanh xe thu cũng xuất hiện ở frame khác, nên có thể lặp ở nhiều frame.
- **Đề nghị:** lọc box có tâm trong vùng xe thu (≈ 2,5 m quanh gốc tọa độ) sau suy luận.
- **Đã làm:** chưa sửa (lỗi lẻ, lô vẫn có thể Release); cần xem camera hai box này.
