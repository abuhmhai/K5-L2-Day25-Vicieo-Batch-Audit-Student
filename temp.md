Terminal (Mac)

curl -fL -o d25-lots.enc https://github.com/VinUni-AI20k/K5-L23-Day25-Batch-Audit-Student/releases/download/d25-lots-v1/d25-lots.enc
ls -l d25-lots.enc   # đủ là 163952712 byte
tải · d25-lots.enc
14:00–14:10
0/3
T0 · Nhận lô, chia vai
Máy mình
Mở gói, tạo task lo3, chép mẫu vào ket-qua/ cho cả nhóm.

Terminal

python -m labkit.vault unlock d25-lots.enc --out data
python check_setup.py --data data --cvat-url http://localhost:8080
tạo · data/

Terminal

python scripts/prelabel.py create --group <NHOM> --lot 3 --host http://localhost:8080 --user <tài-khoản-cvat>
python check_setup.py --data data --cvat-url http://localhost:8080 --lots lo3
tạo · task D25-<NHOM>-lo3

Terminal

python -c "from pathlib import Path; Path('ket-qua/tickets').mkdir(parents=True, exist_ok=True); Path('local').mkdir(exist_ok=True)"
python -c "import shutil, glob; [shutil.copy(p, 'ket-qua/') for p in glob.glob('templates/*.md') + glob.glob('templates/*.csv') if not p.endswith('ticket.md')]; shutil.copy('templates/diagnosis.example.json', 'ket-qua/diagnosis.json'); [shutil.copy('templates/ticket.md', 'ket-qua/tickets/TK-%d.md' % i) for i in (1, 2, 3)]"
git add ket-qua
git commit -m "Copy Day 25 templates"
git pull --rebase
git push
tạo · ket-qua/*.md, *.csv
tạo · ket-qua/diagnosis.json
tạo · ket-qua/tickets/TK-1..3.md
Gửi
H
T
H
T
cả nhóm: Báo đã đẩy mẫu
14:10–14:40
0/2
T1 · Đo mốc đối chiếu
Máy mình
Chuẩn bị nhật ký và bảng đếm lượt.

đọc · ket-qua/audit_log.csv
đọc · ket-qua/fix_log.csv
Gửi
H
T
H
T
cả nhóm: Mẫu một dòng nhật ký
14:40–15:00
0/1
T2 · Kế hoạch và ngân sách
Máy mình
Chia 40 lượt soi cho 6 lô cùng Hải.

Gửi
H
Hải: Bảng chia lượt cho audit_plan.md
15:00–15:50
0/2
T3 · Viết script đo cả lô
Máy mình
Dựng khung báo cáo lỗi model và phiếu lỗi để T5 chỉ việc điền số.
sửa · ket-qua/model_defect_report.md

15:50–16:02
Giờ đổi vòng là gợi ý
0/4
T4 · Vòng 1 · Đọc báo cáo script
Máy mình
Đọc báo cáo script của lo4, chưa mở box.
Terminal

git pull --rebase

đọc · ket-qua/batch_report.json
đọc · ket-qua/flags.csv

sửa · phiếu cá nhân
Gửi
H
Hạnh: Mã L-* nghi ngờ, con số, danh sách box nên mở
16:02–16:28
Giờ đổi vòng là gợi ý
0/5
T4 · Vòng 2 · Mở box và sửa
Máy mình
Sửa lo3 trên máy mình, đồng thời ghi mọi dòng nhật ký cả nhóm gửi.

Gửi
N
Ngân: Từng dòng audit_log.csv

Terminal

python scripts/fix_lot.py data/lo3/prelabel.json --out ket-qua/lo3_fixed.json --dz -0.4
python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json
tạo · ket-qua/lo3_fixed.json

Gửi
N
Ngân: Dòng fix_log.csv

Terminal

git add ket-qua/lo3_fixed.json
git commit -m "Fix lo3"
git pull --rebase
git push
sửa · phiếu cá nhân
16:28–16:42
Giờ đổi vòng là gợi ý
0/5
T4 · Vòng 3 · Xác minh sau sửa
Máy Trang
Ngồi máy Trang, mở lại box khác để xác minh bản sửa của lo1, lo2.
Terminal

git pull --rebase

Terminal

python scripts/prelabel.py push ket-qua/lo1_fixed.json --host http://localhost:8080 --user <tài-khoản-cvat> --task <id-task-moi>
python scripts/prelabel.py push ket-qua/lo2_fixed.json --host http://localhost:8080 --user <tài-khoản-cvat> --task <id-task-moi>

Gửi
N
Ngân: Dòng audit_log.csv

Gửi
T
Trang: Giữ / hoàn tác, kèm số
sửa · phiếu cá nhân
16:42–16:45
Giờ đổi vòng là gợi ý
0/2
T4 · Gom tệp, chạy lại script
Máy Trang
Chốt nhật ký và đẩy lên để Trang chạy báo cáo.

Terminal

git add ket-qua/audit_log.csv ket-qua/fix_log.csv
git commit -m "Audit and fix logs"
git pull --rebase
git push
sửa · ket-qua/audit_log.csv
sửa · ket-qua/fix_log.csv
Gửi
T
Trang: Báo đã đẩy nhật ký
16:45–17:10
0/3
T5 · Báo cáo lỗi model
Máy mình
Hoàn tất báo cáo lỗi model và gom đủ ít nhất 3 phiếu lỗi.

sửa · ket-qua/model_defect_report.md

sửa · ket-qua/tickets/TK-3.md
Terminal

git add ket-qua/model_defect_report.md ket-qua/tickets/TK-3.md
git commit -m "Model defect report"
git pull --rebase
git push
17:10–17:25
0/1
T6 · QC, quyết định, khóa bài
Máy mình
Xem box QC của lo3.

Terminal

git pull --rebase
Gửi
H
Hạnh: Các dòng qc.csv đã điền
17:25–17:40
0/2
T7 · Công bố đáp án
Tại lớp
Nghe đáp án, tự đối chiếu.

sửa · phiếu cá nhân

Gửi
T
Tuấn: Một câu, có số
17:40–18:00
0/1
T8 · Phản biện
Tại lớp
Trả lời chất vấn phần ngân sách và nhật ký.

Hạn LMS 11:59 sáng hôm sau
Đang diễn ra
0/2
Sau buổi · Nộp bài
Máy mình
Báo cáo cá nhân và nộp LMS.

Terminal

git add report/team
git commit -m "Add personal report P3"
git pull --rebase
git push
tạo · report/team/<MSSV>_<HoTen>.md

