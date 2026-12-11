# Ghi chú script · Nhóm N01

1. Quy tắc đo cả batch bắt được gì, với ngưỡng nào:
2. Cảnh báo nhầm đã thấy (batch nào, vì sao):
3. Thứ script không bắt được và cách nhóm bù bằng cách mở box:

## Nhận xét P1

Đọc `src/batch_checks.py` bản starter, chưa chạy trên 6 lô vì gói chưa mở. Chưa có cảnh báo nhầm đã thấy trên dữ liệu thật. Rủi ro nhìn thấy từ code:

- Box: `rule_base` gắn E2 khi |đáy box − `ctx.ground_z`| > 0,3 m. `rule_size` gắn E3 khi kích thước ra ngoài Bảng 4.3 nới ±15%. `rule_points` gắn E6 khi trong box có dưới 5 điểm. Comment trong code nói vật xa hoặc bị che cũng ít điểm, nên E6 dễ báo nhầm.
- Cả lô: chỉ có `batch_rule_base`. Trung vị đáy theo class so với mốc README, ngưỡng 0,25 m, và class chỉ cần n ≥ 5 là được gắn `L-Z`. Ngưỡng này chặt hơn 0,3 m trong kế hoạch, không so với 5 lô còn lại, và mẫu n = 5–7 mỏng hơn mốc n ≥ 8. Có thể gắn `L-Z` cho một class nhỏ hoặc một lệch mà lô khác cũng có.
- Script chưa có luật cả lô cho trung vị dài/rộng/cao và tỉ lệ trong Bảng 4.3 (`L-SIZE`), lệch tâm box với tâm điểm (`L-XY`), tỉ lệ Cyclist lệch yaw > 135° so với Car trong 8 m (`L-YAW`), và tỉ lệ mã E. Bốn chỉ số này nằm trong `ket-qua/audit_plan.md`.
- Cách bù khi chưa có luật: P1 tính các trung vị đó rồi mới kết luận. `L-YAW` chỉ là dấu hiệu, cần xem camera ít nhất 2 box trước khi gọi lỗi cả lô. Không gắn `L-*` chỉ vì vài box E6.
