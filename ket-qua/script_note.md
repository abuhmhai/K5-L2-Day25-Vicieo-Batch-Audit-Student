# Ghi chú script · Nhóm N01

Lệnh: `python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv` (chỉ box trong 50 m). Mọi luật cả lô so một lô với **trung vị của 5 lô còn lại** cùng class, class cần n ≥ 8 (`MIN_N`), theo kế hoạch: lệch giống nhau ở mọi lô là lỗi model, không phải lỗi lô. Mỗi luật ghi `evidence` cho mọi lô, kể cả lô không bị cờ (`flag: false`).

1. Quy tắc đo cả batch bắt được gì, với ngưỡng nào:

| Luật | Đo | Cờ khi | Kết quả |
|---|---|---|---|
| `batch_rule_size` (L-SIZE) | trung vị l/w/h, tỉ lệ trong Bảng 4.3 | một tỉ lệ l/w/h so với các lô khác lệch > 10 % **và** tỉ lệ trong bảng thấp hơn các lô khác ≥ 25 điểm % | **lo4 Car**: 3,54 × 1,49 × 1,27 = 0,88 / 0,86 / 0,85 × các lô khác, 0 % trong bảng (các lô khác 57 %), n = 135. **lo2 Cyclist**: cao 1,48 (0,84 ×), 53 % trong bảng (các lô khác 97 %), n = 30. **lo5 Pedestrian**: dài 0,98 (1,23 ×), 20 % trong bảng (83 %), n = 10 |
| `batch_rule_ground` (L-Z) | trung vị (đáy box − `ctx.ground_z`) | \|lệch\| > 0,3 m **và** lệch khỏi các lô khác > 0,1 m | **lo6 Car** +0,52 m (các lô khác +0,08), **lo6 Cyclist** +0,56 (+0,12). **lo5 Pedestrian** +0,49 (+0,15), n = 10 |
| `batch_rule_base` (L-Z, starter đã chỉnh) | trung vị đáy box so với mốc README | lệch mốc > 0,3 m **và** lệch các lô khác > 0,1 m, n ≥ 8 | lo6 (Car −1,23, Cyclist −0,89); lo1 Cyclist −1,18; lo4 Cyclist −1,14 (xem mục 2) |
| `batch_rule_center` (L-XY) | trung vị độ lệch có dấu (x, y thế giới) tâm box → tâm điểm trong box (`ctx.points_in`, ≥ 10 điểm) | \|lệch\| > 0,2 m **và** cách độ lệch các lô khác > 0,2 m; Car chỉ ghi số | **lo1 Cyclist** (−0,17; +0,23) so với các lô khác (0,00; +0,02), n = 64. Đo trên vùng rộng hơn box: Cyclist lo1 lệch +0,37 m theo y, Pedestrian lo1 +0,39 m; các lô khác ≈ 0 |
| `batch_rule_reversed_cyclist` (dấu hiệu L-YAW) | tỉ lệ Cyclist lệch yaw > 135° so với Car gần nhất trong 8 m (`ctx.neighbors`); thêm Car–Car để tham khảo | cao hơn các lô khác ≥ 30 điểm % | Không lô nào. Cao nhất lo3 0,41 (n = 17, các lô khác 0,20), lo6 0,37 |
| `batch_rule_ecode` | tỉ lệ box theo mã E của luật box | một mã ≥ 25 % box **và** ≥ 2 × các lô khác | **lo4 E3** 29 % (các lô khác 1 %); **lo6 E2** 70 % (31 %) |

2. Cảnh báo nhầm đã thấy (batch nào, vì sao):

- **lo3 L-Z của starter là báo nhầm.** Starter gắn cờ chỉ vì 7 Pedestrian (đáy −1,73 so với mốc −1,46), với n ≥ 5 và ngưỡng 0,25 m. Car (−1,72) và Cyclist (−1,55) khớp mốc; đáy − mặt đất của Car lo3 là +0,05 m. Đã sửa `batch_rule_base` theo kế hoạch (n ≥ 8, 0,3 m, so với các lô khác): lo3 hết cờ.
- **lo2 Car L-XY (bản đầu của luật) là báo nhầm.** Đo độ lớn khoảng cách thì Car lo2 1,21 m so với 0,98 m. Nhưng mọi lô đều lệch 0,2–0,6 m theo chiều dọc xe vì LiDAR chỉ thấy mặt gần của xe (lo1 −0,43, lo2 −0,42, lo6 −0,36 theo x). Đã đổi sang độ lệch có dấu và chỉ ghi số cho Car.
- **lo1, lo4 Cyclist L-Z (đáy tuyệt đối) nhiều khả năng là báo nhầm.** Đáy cao hơn mốc ~0,4 m, nhưng so với mặt đất quanh box chỉ +0,21 m (các lô khác +0,12), dưới ngưỡng `batch_rule_ground`. Mặt đất quanh xe đạp ở hai lô này cao hơn (vỉa hè/địa hình), không phải box bị nâng. Cần mở 1–2 Cyclist mỗi lô, xem góc bên để xác nhận.
- **lo5 Pedestrian (L-SIZE, L-Z)** chỉ có n = 10: bằng chứng mỏng, có thể là vài box lẻ. Không kết luận lỗi cả lô nếu chưa mở box (tối đa 3).

3. Thứ script không bắt được và cách nhóm bù bằng cách mở box:

- **Hướng (L-YAW):** chỉ có dấu hiệu Cyclist so với Car; xe đi ngược chiều là bình thường, nên không phân biệt được lỗi model với giao thông thật. Bù: lo3 (0,41) và lo6 (0,37) mở 2 Cyclist mỗi lô, xem ảnh camera ít nhất 2 lần.
- **Lệch xy của Car:** tâm điểm luôn lệch về phía cảm biến nên luật bỏ qua Car. Một lô dời Car 0,3 m sẽ lọt. Bù: khi mở Car ở vòng 2, xem BEV xem đám điểm có nằm gọn trong box.
- **Thiếu box (E5), sai class (E4), occluded sai (E8):** script không đo. Bù: ghi khi mở box, đưa vào phiếu lỗi.
- **Class nhỏ** (Pedestrian n = 5–13, Truck 8–11, Bus 2–4): không đủ n để so các lô; chỉ ghi số.
- **`ground_z`** trả None khi quanh box ít điểm (box xa): 5–10 % box không có số đáy − mặt đất.

## Nhận xét P1

Các luật trong bảng mục 1 đã đo đúng chỉ số của kế hoạch: kích thước so với Bảng 4.3 và với các lô khác, đáy so với mặt đất, lệch tâm, dấu hiệu Cyclist quay ngược, tỉ lệ mã E. Ngưỡng n ≥ 8 và việc so với 5 lô còn lại khớp `ket-qua/audit_plan.md`.

P1 không gọi `L-SIZE` cho lo2. Cyclist cao 1,48 m (0,84 × các lô khác) và chỉ 53 % trong Bảng 4.3, nhưng ở Cyclist có đủ điểm, đỉnh đám điểm 1,54 m khớp chiều cao box 1,52 m (`TK-4`). Cờ kích thước ở đây là dấu hiệu, chưa phải lỗi cả lô. `L-YAW` vẫn chỉ là dấu hiệu: lo3 0,41 và lo6 0,37 chưa được xem camera, nên không gắn `L-YAW`.
