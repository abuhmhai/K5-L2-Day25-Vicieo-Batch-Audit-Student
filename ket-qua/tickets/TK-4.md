# TK-4 · lo2: không có pp_id và score, không truy được về model

- **Mã:** TK-4
- **Batch:** lo2
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** L-OTHER
- **Hiện tượng:** 0/145 box của lo2 có `pp_id` và score (5 lô khác: 100 % box có `pp_id`, khoảng một nửa có score); lo2 có Truck (11) và Bus (4), các lô khác không có.
- **Bằng chứng:** đọc `data/lo2/prelabel.json`; `batch_report.json` lo2 `batch_rule_size`: Cyclist cao 1,48 m (0,84 × lô khác), 53 % trong Bảng 4.3 (lô khác 97 %). Nhưng ở 19 Cyclist có ≥ 40 điểm, đỉnh đám điểm cao 1,54 m trên mặt đất, khớp chiều cao box 1,52 m: box khớp dữ liệu, chưa chứng minh được lỗi kích thước.
- **Ví dụ:** s01f44 p19 (Cyclist, cao 1,54 m, đỉnh điểm 1,55 m); s02f22 p14 (Cyclist, 1,50 m, đỉnh điểm 1,61 m).
- **Tác động:** 145 box; không đối chiếu được với lượt chạy model nào, không tìm được box theo `pp_id` trong CVAT, nên khó QC và khó báo lỗi cho đội model.
- **Đề nghị:** xuất lại lo2 từ cùng pipeline có `pp_id`/score; xác nhận Cyclist lo2 thấp là thật (xe đạp không người lái, trẻ em) hay do model trước khi gọi `L-SIZE`.
- **Đã làm:** không sửa kích thước (bằng chứng mâu thuẫn). Đề nghị mở 3 Cyclist lo2 xem camera ở vòng 2.
