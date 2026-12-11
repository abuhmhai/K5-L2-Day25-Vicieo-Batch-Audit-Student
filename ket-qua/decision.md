# Quyết định cho 6 batch · Nhóm N01

Seed QC: `random.seed("N01")` · lệnh: `python scripts/qc_sample.py draw data --group N01 --fixed ket-qua --out ket-qua/qc.csv` · số box: 60 (lo1 14, lo2 10, lo3 9, lo4 9, lo5 9, lo6 9; mọi lô ≥ 8, không lô nào thiếu box đủ điều kiện)

QC rút trên file cuối (lo1, lo4, lo6 là `_fixed.json`; lo2, lo3, lo5 là pre-label gốc). Người chấm P4. Mỗi box được kiểm bằng điểm LiDAR (script, chưa xem camera): E2 khi |đáy − mặt đất ngay dưới box| > 0,3 m (dùng vòng quanh box khi dưới box < 20 điểm), E3 khi ngoài Bảng 4.3 nới ±15 %, E6 khi < 5 điểm trong box, E7 khi tâm Cyclist/Pedestrian lệch đám điểm > 0,3 m. Tổng hợp: `python scripts/qc_sample.py summary ket-qua/qc.csv --data data --fixed ket-qua`.

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---|---:|---|---|
| lo1 | Release | L-XY (Cyclist, Pedestrian) — đã sửa | 5/14 | 2 | model | Trước sửa: tâm Cyclist lệch (−0,17; +0,23) m, lô khác (0,00; +0,02); sau `--dx -0.09 --dy 0.37` (Pedestrian `-0.17/0.39`): (−0,12; +0,02), hết L-XY. Cờ L-Z còn lại (đáy − mặt đất vòng quanh +0,30) là báo nhầm: đo mặt đất ngay dưới box thì Cyclist lo1 +0,02 m, như lô khác (−0,07 … −0,01). QC: lỗi lẻ, khác mã (E2 4, E6 2 box Car 0 điểm, E7 1) |
| lo2 | Hold | chưa kết luận (nghi L-SIZE Cyclist) | 3/10 | 1 | quy trình | 0/145 box có `pp_id`/score (lô khác 100 %), không truy được về model. Cyclist cao 1,48 m (0,84 × lô khác), 53 % trong Bảng 4.3 (lô khác 97 %), nhưng đỉnh đám điểm 1,54 m khớp box 1,52 m. QC: E3 2/10 Cyclist ngắn. Bằng chứng mâu thuẫn nên Hold, chờ xuất lại có `pp_id` và xem camera |
| lo3 | Release | không | 4/9 | 0 | model | `batch_report_sau_sua.json` không cờ lo3 (cờ L-Z của starter là báo nhầm do 7 Pedestrian). QC E2 3/9 nhưng lệch hai chiều (−0,30; +0,58; −0,32 m), hai box sát ngưỡng → lỗi lẻ, vào TK-5; không phải "cùng một lỗi lặp" |
| lo4 | Release | L-SIZE (Car) — đã sửa | 1/9 | 0 | model | Trước: Car 0,88/0,86/0,85 × lô khác, 0 % trong Bảng 4.3, E3 29 %. Sau `--class Car --scale-l 1.140 --scale-w 1.168 --scale-h 1.174 --keep-base`: 1,00/1,00/1,00, 54 % (lô khác 57 %), E3 1 %. QC: 8/9 OK |
| lo5 | Release | không | 1/9 | 0 | model | Car/Cyclist khớp lô khác. Cờ Pedestrian (L-SIZE, L-Z) chỉ từ 10 box, lệch rải rác (−0,45 … +1,06 m); tỉ lệ Pedestrian trong Bảng 4.3 dao động ở mọi lô (lo6 40 %, lo4 60 %, lo1 67 %) → độ ồn của model trên class nhỏ, không phải lỗi riêng lô. QC: 8/9 OK |
| lo6 | Release | L-Z (mọi class) — đã sửa | 2/9 | 0 | model | Trước: đáy − mặt đất Car +0,52, Cyclist +0,56 m (lô khác +0,08 / +0,12), E2 70 %. Sau `--dz -0.44`: +0,08 / +0,12, E2 37 % (lô khác 31 %), hết L-Z. QC: 7/9 OK |

Luật quyết định nhóm dùng: giữ luật trong README. Riêng lo3, công cụ `summary` gợi ý Rework vì E2 = 3/9 > 30 %; nhóm chọn Release vì README chỉ coi là "còn lỗi cả lô" khi `batch_report_sau_sua.json` vẫn cảnh báo lô (lo3 không bị cờ) hoặc QC thấy cùng một lỗi lặp trên nhiều box; ba box E2 lệch ngược chiều nhau và hai box chỉ vượt ngưỡng 0,00–0,02 m. lo2 chọn Hold vì cảnh báo L-SIZE mâu thuẫn với đám điểm và lô không truy được về lượt chạy model.

Hạn chế: QC kiểm bằng điểm LiDAR, chưa xem ảnh camera nên E1, E4, E5, E8 chưa được chấm.
