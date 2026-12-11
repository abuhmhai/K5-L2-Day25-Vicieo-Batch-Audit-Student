# Pre-label có tiết kiệm công không · Nhóm N01

Frame Day 24 đã đo: s01f14 · bản CSV sau khi sửa: `local/t1_final.csv` · lệnh: `python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s01f14` (và 2 lệnh `cost` còn lại với `local/day24_v1.csv`)

Pre-label: PointPillars Day 14, cấu hình `d14_272/best_config.json` → 27 box (18 Car, 7 Cyclist, 2 Pedestrian), `local/t1_pp.json` → `local/t1_pre.csv`.

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa | 23 | 0 | 4 | 0 | 1,2 |
| pre-label → Day 24 v1 | 8 | 10 | 9 | 0 | 7,7 |
| bản bạn sửa → Day 24 v1 | 5 | 9 | 9 | 4 | 11,2 |

Vẽ mới toàn bộ tốn 1 × số box. Sửa pre-label tiết kiệm được: so với Day 24 v1 (18 box), vẽ mới tốn 18, sửa pre-label tốn 7,7 → tiết kiệm 57,2 %. Với bản tôi sửa (23 box), vẽ mới tốn 23, sửa tốn 1,2 → tiết kiệm 94,8 %. Phạm vi: chỉ xử lý 10 box đầu (pp_id 0–9), giữ 0, 1, 2, 3, 5, 8 và xóa 4, 6, 7, 9; không sửa box nào; pp_id 10–26 để nguyên. Không ghi nhận vật nào model bỏ sót (thêm = 0). Bản sửa còn cách Day 24 v1 11,2 công: 4 box tôi xóa (pp_id 4, 6, 7, 9) Day 24 coi là vật thật (thêm 4); 9 box pp_id 18–26 nằm ngoài 10 box đầu nên chưa xóa (xóa 9); 9 box còn lệch độ cao/tâm so với v1 (sửa 9), trong đó pp_id 0 (dời tâm 0,67 m) và pp_id 5 (hạ 1,05 m) tôi đã giữ nguyên. Lần thử đầu (xóa cả ngoài phạm vi, 20 box) lưu ở `local/t1_final_lan1.csv`.

Một lỗi `checks.py` bắt được: p6 (pp_id 5, Car 36 m) bị cờ E2 `R_DAY` (đáy box lệch mặt đất); Day 24 v1 đúng là hạ box này 1,05 m. `checks.py` cho 21 cờ trên 27 box. · Một lỗi nó bỏ sót: p1 (pp_id 0, Car 0,96) không bị cờ nào, nhưng Day 24 v1 phải dời tâm 0,67 m; các box sai p19, p20, p24 (pp_id 18, 19, 23) cũng không bị cờ dù đã bị xóa ở v1.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| s01f14 | p2 (pp_id 1) | Car | 0,90 | Gần xe (3,5 m), 2995 điểm, khớp hoàn toàn box Day 24 (lệch tâm 0, kích thước 0, yaw 0) |
| s01f14 | p3 (pp_id 2) | Car | 0,84 | 186 điểm ở 26 m, khớp hoàn toàn Day 24 v1 |
| s01f14 | p4 (pp_id 3) | Car | 0,82 | 324 điểm ở 20 m, khớp hoàn toàn Day 24 v1 |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| s01f14 | p26 (pp_id 25) | Pedestrian | 0,25 | 536 điểm nhưng không có vật tương ứng trong Day 24 v1 (cách box gần nhất 9,3 m), score thấp → bị xóa |
| s01f14 | p21 (pp_id 20) | Car | 0,36 | Chỉ 13 điểm ở 47 m, sát giới hạn 50 m, không có trong Day 24 v1 → bị xóa |
| s01f14 | p6 (pp_id 5) | Car | 0,68 | Đúng vật nhưng chỉ 20 điểm ở 36 m; độ cao lệch 1,05 m so với Day 24 v1 → phải sửa z |

Tôi tin model ở Car gần (< 30 m, nhiều điểm, score ≥ 0,8) vì trong 4 box Car score ≥ 0,8 trong 30 m, 3 box giữ nguyên và 1 box chỉ dời tâm 0,67 m; cả 9 box score ≤ 0,40 (pp_id 18–26) đều bị xóa ở Day 24 v1, và Cyclist/box xa thường lệch độ cao (0,3–0,8 m).
