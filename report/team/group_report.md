# Báo cáo nhóm · Day 25

- **Mã nhóm và level:** N01 · L2
- **Phân công:** [TEAM.md](../../TEAM.md) (P1 Hải · P2 Trang · P3 Ngân · P4 Hạnh · P5 Tuấn)
- **Dẫn chứng:** [ket-qua/](../../ket-qua/) — `audit_plan.md`, `batch_report.json`, `batch_report_sau_sua.json`, `script_note.md`, `audit_log.csv`, `fix_log.csv`, `lo1/lo4/lo6_fixed.json`, `model_defect_report.md`, `tickets/TK-1…5.md`, `qc.csv`, `decision.md`, `diagnosis.json`, `present.pdf`

## Bảng 6 lô

| Lô | Chẩn đoán ban đầu (script) | Phép sửa giữ lại | Sau sửa | QC (60 box, seed N01): OK / chinh / nang | Quyết định |
|---|---|---|---|---|---|
| lo1 | L-XY Cyclist/Pedestrian: tâm lệch (−0,17; +0,23) m, lô khác (0,00; +0,02) | Cyclist dx −0,09 dy +0,37; Pedestrian dx −0,17 dy +0,39 (78 box) | tâm (−0,12; +0,02) m, hết L-XY; cờ L-Z còn lại là báo nhầm (mặt đất ngay dưới box +0,02 m) | 7 / 5 / 2 | Release · model |
| lo2 | nghi L-SIZE Cyclist: cao 1,48 m (0,84 ×), 53 % trong Bảng 4.3 | không sửa | — (đỉnh đám điểm 1,54 m khớp box; 0/145 box có `pp_id`) | 6 / 3 / 1 | Hold · quy trình |
| lo3 | starter gắn L-Z (báo nhầm, 7 Pedestrian) | không sửa | không cờ | 5 / 4 / 0 | Release · model |
| lo4 | L-SIZE Car: 0,88 / 0,86 / 0,85 × lô khác, 0 % trong Bảng 4.3 | Car scale 1,140 / 1,168 / 1,174, giữ đáy (135 box) | 1,00 / 1,00 / 1,00, 54 % trong bảng, E3 29 % → 1 % | 8 / 1 / 0 | Release · model |
| lo5 | cờ Pedestrian (n = 10), Car/Cyclist sạch | không sửa | — | 8 / 1 / 0 | Release · model |
| lo6 | L-Z mọi class: đáy − mặt đất Car +0,52, Cyclist +0,56 m | dz −0,44 (192 box) | +0,08 / +0,12 m như lô khác, E2 70 % → 37 % | 7 / 2 / 0 | Release · model |

Ngân sách: 11/40 lượt mở box (`audit_report.py`). T1: sửa pre-label s01f14 tiết kiệm 94,8 % so với vẽ mới (`prelabel_report.md`).

P1 xem lại lo2 sau QC: giữ **Hold**. Cyclist cao 1,48 m nhưng đỉnh đám điểm 1,54 m khớp box 1,52 m, nên không gọi `L-SIZE`; 0/145 box có `pp_id` nên `root_cause` vẫn là `quy trình`. Không sửa `diagnosis.json`.

Cách kiểm: box mở ở T4 và 60 box QC được kiểm bằng điểm LiDAR (script đo đáy so với mặt đất, kích thước, số điểm, lệch tâm), chưa đối chiếu ảnh camera; E1, E4, E5, E8 chưa được chấm.

## Kết luận sau phản biện và điều nhóm bỏ sót

- Lỗi thật Coach công bố: <điền sau T7>
- Điều nhóm bỏ sót: <điền sau T7>
- Giữ hay đổi quyết định, và số liệu giải thích: <điền sau T8; nếu đổi, ghi `ket-qua/verdict_revised.json`>
