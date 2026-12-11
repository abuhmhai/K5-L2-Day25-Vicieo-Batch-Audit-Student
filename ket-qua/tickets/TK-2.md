# TK-2 · lo6: mọi box bị nâng ~0,44 m khỏi mặt đất

- **Mã:** TK-2
- **Batch:** lo6
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-Z
- **Hiện tượng:** trung vị đáy box − mặt đất: Car +0,52 m, Cyclist +0,56 m, trong khi 5 lô khác là +0,08 và +0,12 m; đáy tuyệt đối Car −1,23 m so với mốc −1,74 m.
- **Bằng chứng:** `batch_report.json` lo6 `batch_rule_ground`, `batch_rule_base`, `batch_rule_ecode` (E2 70 % box, các lô khác 31 %); bảng mục 2 `model_defect_report.md`: E2 ở Car 91 % (< 15 m), 63 % (15–30 m), 71 % (30–50 m). Mặt đất quanh box lo6 ở ~−1,75 m như các lô khác: đám điểm không lệch, chỉ box lệch.
- **Ví dụ:** s05f41 p1 (pp_id 876, Car, 2679 điểm): đáy cao hơn mặt đất 0,63 m; s05f41 p7 (pp_id 500) +0,57 m; s04f47 p8 (pp_id 558) +0,60 m.
- **Tác động:** 135/192 box trong 50 m bị E2; cả Car và Cyclist; Release nguyên bản thì mọi box lơ lửng, sai độ cao 3D.
- **Đề nghị:** kiểm hậu xử lý z (kiểu `delta_z`/ground offset) của lượt chạy lo6; thêm kiểm trung vị (đáy − mặt đất) theo lô trước khi xuất.
- **Đã làm:** đo được tham số sửa `--dz -0.44` cho mọi class (lệch so với các lô khác: Car −0,44, Cyclist −0,44). Phép sửa thuộc P1 ở vòng 2; số sau sửa ghi ở `fix_log.csv`.
