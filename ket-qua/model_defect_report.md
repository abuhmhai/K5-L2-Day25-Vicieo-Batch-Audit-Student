# Báo cáo lỗi model · Nhóm N01

## 1. Tóm tắt

Hai lô hỏng rõ do lỗi lặp trên cả lô: **lo4** có Car bị co còn ~0,86 (`L-SIZE`, 135 box) và **lo6** có mọi box bị nâng ~+0,44 m so với mặt đất (`L-Z`, 70 % box bị E2). **lo1** có Cyclist/Pedestrian lệch ~0,35 m theo +y (`L-XY`, 80 % box lệch > 0,2 m). lo4 đã sửa bằng một phép co giãn (`ket-qua/lo4_fixed.json`, kiểm lại: kích thước 1,00 × các lô khác, E3 29 % → 1 %). lo2 không có `pp_id`/score trên 145/145 box nên không truy được về lượt chạy model; Cyclist lo2 thấp (1,48 m) nhưng khớp đám điểm, chưa đủ để gọi lỗi cả lô. lo3 và lo5 chỉ có lỗi lẻ. Toàn bộ số đo lấy từ điểm LiDAR (script), chưa đối chiếu ảnh camera.

## 2. Lỗi theo class × khoảng cách × batch

Tỉ lệ box pre-label gốc (chưa sửa) bị luật box gắn cờ, trong 50 m: E2 = đáy lệch mặt đất > 0,3 m, E3 = ngoài Bảng 4.3 nới ±15 %, E6 = < 5 điểm trong box. Dạng: `% (box có cờ/tổng; số box theo mã)`.

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 34 % (10/29; E2 9, E6 2) | 40 % (22/55; E2 18, E3 1, E6 6) | 42 % (24/57; E2 23, E6 4) | `rule_*` trên `data/lo1/prelabel.json` |
| lo1 | Cyclist | 78 % (7/9; E2 7) | 66 % (23/35; E2 21, E6 2) | 32 % (8/25; E2 7, E6 2) | như trên |
| lo1 | Pedestrian | 0 % (0/1) | 67 % (2/3) | 80 % (4/5) | như trên, n nhỏ |
| lo2 | Car | 6 % (1/17; E2 1) | 18 % (3/17; E2 3) | 15 % (4/27; E2 3, E3 1) | `data/lo2/prelabel.json` |
| lo2 | Cyclist | 0 % (0/3) | 31 % (5/16; E2 4, E3 4) | 36 % (4/11; E2 1, E3 4) | như trên |
| lo2 | Pedestrian | 33 % (1/3) | 0 % (0/5) | 20 % (1/5) | n nhỏ |
| lo3 | Car | 13 % (4/31; E2 3, E3 1) | 14 % (6/43; E2 5, E6 2) | 36 % (23/64; E2 22, E6 2) | `data/lo3/prelabel.json` |
| lo3 | Cyclist | 44 % (4/9; E2 4) | 33 % (5/15; E2 5) | 43 % (6/14; E2 6) | như trên |
| lo4 | Car | 61 % (17/28; E2 10, E3 15) | 47 % (24/51; E2 14, E3 18, E6 4) | 43 % (24/56; E2 12, E3 15, E6 5) | `data/lo4/prelabel.json` |
| lo4 | Cyclist | 75 % (3/4; E2 3) | 62 % (10/16; E2 10) | 10 % (1/10; E2 1) | như trên |
| lo5 | Car | 28 % (8/29; E2 8) | 47 % (17/36; E2 13, E6 8) | 28 % (16/58; E2 15, E6 2) | `data/lo5/prelabel.json` |
| lo5 | Cyclist | 75 % (3/4; E2 3) | 38 % (9/24; E2 9) | 29 % (6/21; E2 6) | như trên |
| lo5 | Pedestrian | 100 % (2/2) | 50 % (3/6) | 100 % (2/2) | n nhỏ |
| lo6 | Car | **91 %** (29/32; E2 29, E6 1) | **63 %** (32/51; E2 32, E6 3) | **71 %** (32/45; E2 30, E6 4) | `data/lo6/prelabel.json` |
| lo6 | Cyclist | **100 %** (9/9; E2 9) | **81 %** (25/31; E2 25) | 32 % (6/19; E2 6) | như trên |
| **6 lô** | Car | 42 % (69/166) | 41 % (104/253) | 40 % (123/307) | tổng |
| **6 lô** | Cyclist | **68 %** (26/38) | 56 % (77/137) | 31 % (31/100) | tổng |

Đọc bảng: E3 chỉ dồn ở lo4 Car (48/135 box, các lô khác ≤ 1 box/ô). lo6 bị E2 ở mọi khoảng cách. Cyclist gần (< 15 m) bị E2 nhiều ở mọi lô trừ lo2 (lo1 78 %, lo3 44 %, lo4 75 %, lo5 75 %): đó là điểm yếu chung của model, không phải của một lô. E2 của Car ở các lô sạch (13–47 %) một phần do `ground_z` ước lượng kém ở vùng xa và đông xe.

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo4 | model (cấu hình kích thước Car của lượt chạy lô này) | Chỉ Car bị co (0,88 / 0,86 / 0,85 × lô khác), Cyclist lo4 bình thường (1,01 / 0,98 / 1,01); phóng to Car cùng tỉ lệ thêm 112 % điểm ở lo4, chỉ 8 % ở lo3/lo5; 3/3 box mở có 47–58 % điểm xe nằm ngoài box. Cùng model ở 5 lô kia không co. |
| lo6 | model (lệch z sau suy luận, kiểu `delta_z` ≈ +0,44 m) | Đáy − mặt đất: Car +0,52 m, Cyclist +0,56 m (các lô khác +0,08 / +0,12); mặt đất quanh box lo6 ở ~−1,75 m như các lô khác, nên đám điểm không lệch, chỉ box lệch → không phải cảm biến. |
| lo1 | model (lệch tâm theo +y riêng Cyclist/Pedestrian) | Trung vị lệch tâm box → tâm điểm: +0,35 m theo y, 80 % trong 69 box lệch > 0,2 m; Cyclist các lô khác ≈ 0; Car lo1 không lệch khác các lô khác. |
| lo2 | quy trình | 0/145 box có `pp_id` và score (các lô khác 100 % có `pp_id`), có Truck/Bus mà lô khác không có → lô không đến từ cùng một lượt xuất pre-label, không truy được về model. Cyclist cao 1,48 m (0,84 ×) nhưng đỉnh đám điểm 1,54 m khớp box 1,52 m. |
| lo3, lo5 | model (lỗi lẻ) | Script không gắn cờ cả lô sau khi bỏ cờ nhầm của starter; lỗi thấy được là box lẻ (lo3 s01f33 p8 nghi E6, p21 E2). lo5 Pedestrian lệch nhưng chỉ 10 box, rải rác −0,45 đến +1,06 m. |

## 4. So với Day 24

Ở Day 24 (nhóm 40, `audit_log_r1/r2.csv`, 106 lỗi), lỗi người gán chủ yếu là **E2 đáy lệch (49)**, **E1 ngược hướng (22)** và **E6 box ma (17)**, rải rác theo từng người và từng box (ví dụ K1 làm lệch đáy khi kéo ở view Front/Top). Lỗi model ở đây khác ở chỗ **lặp có hệ thống trên cả lô**: một tham số (co giãn ×1,14–1,17, dịch z −0,44 m, dịch y ~0,35 m) giải thích hàng trăm box, nên một phép sửa cả lô thay cho sửa tay từng box.

Giống nhau: **E2 vẫn là lỗi nhiều nhất** ở cả hai (Car 40–42 % box ở mọi khoảng cách, Cyclist gần 68 %), và đều nặng ở box xa/ít điểm. Khác: model **không có dấu hiệu ngược hướng** (tỉ lệ Cyclist ngược so với Car ở mọi lô ≤ 0,41, không lô nào vượt các lô khác ≥ 30 điểm %), trong khi E1 là lỗi thứ hai ở Day 24; E3 của model gom vào một lô (lo4) thay vì rải rác. Ở T1 (frame s01f14), PointPillars cũng tạo 9/27 box ma score ≤ 0,40 và một Car nổi 1,05 m (pp_id 5) — cùng kiểu E6/E2 như Day 24.

## 5. Chưa xem

- **Ảnh camera:** mọi box mở trong T4 được kiểm bằng điểm LiDAR (script), chưa đối chiếu camera. Hướng (E1) và sai class (E4) cần camera.
- **E4, E5, E8** (sai class, thiếu box, occluded sai): script không đo; chưa có số.
- **Pedestrian, Truck, Bus:** n = 2–14 mỗi lô, không đủ để so các lô.
- **lo5 Pedestrian:** 3 box đề nghị mở (s01f40 p29, s02f33 p18, s01f18 p21) do P5 xử lý ở vòng 2; kết quả chưa có khi viết báo cáo.
- **lo6, lo1:** phép sửa do P1/P2 làm; báo cáo này chưa có số sau sửa của hai lô.
- **Box > 50 m:** bị loại khỏi mọi phép đo.
