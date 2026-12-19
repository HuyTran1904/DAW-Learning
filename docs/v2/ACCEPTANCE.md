# Kiểm chứng 2.0 · Windows 11, Python 3.11, Node 22.22.0, Edge

## P1 · thử trong bộ nhớ trên 31146a2

Trong frontend, npm ci, npm run typecheck, lint, build, test:unit (2 đạt), test:e2e (5 đạt). 1440×900, 1366×768, 768×1024, 390×844 cảm ứng và 720×450 DPR 2 mô phỏng không gian 200%. Chưa đo zoom gốc. Hai thao tác từ Hôm nay, y nút nghe 315 và 264 px ở 1366 và 390. Thử sai +150 ms, sửa bằng nút và nộp đúng qua Edge. Đo PCM 48 kHz 115200 mẫu. Xem ảnh 390 trước và sau tự cuộn, nốt 14 hiện ra nhưng nhãn cố định che một phần bước 9. Xem DESIGN.md cho đường dẫn. Chưa đo tương phản toàn bộ.

## P0 · e7e3b93

- git archive HEAD giải nén trong .local-grading/v2-base, không có practice.sqlite3. Dùng Python của .venv gốc chạy python -X utf8 -m pytest -q -rs. 800 đạt, 0 lỗi, 2 bỏ qua do bản sao thiếu launcher .venv, 1 cảnh báo Altair (.local-grading/v2-base.log). Chạy riêng tests/test_install.py và tests/test_v2_baseline.py tại checkout với tmp_path, 9 đạt gồm cả 2 launcher.
- DB trống và schema thiếu updated có ghi chú tiếng Việt. checked_backup → restore sang thư mục khác → đọc và ghi tiếp bằng coach.progress V1. So toàn bộ ID, trường, thời gian và inventory, snapshot cắt còn 35 byte bị từ chối và đích giữ nguyên từng byte. Chưa chuyển DB cá nhân.
- Trên bản sao, python tests/browser_abx.py lần lượt --capture before, --full, --weekly, --long, --questions đều exit 0 (.local-grading/v2-browser.log và v2--*.log). Full kiểm tra xuất và khôi phục. Long đo PCM 120/300 giây và giữ mốc 290 giây. Không kiểm tra mô hình.
- Chạy thêm --capture before với đo DOM trên profile tạm. 24 ảnh .local-grading/before-{home,course,lesson,ear,analyzer,history}-{1440,1366,768,390}.png và v2-metrics.log. Nghe nhanh từ Phòng học 1 lần bấm. Tại 1366 và 390, nút phát y=549/492 px. Cây kỹ năng cao 2189/2946 px, lưu y=1696/2223 px. Không tìm thấy nút Web Audio #play trên Cây kỹ năng.
- Chưa xác minh với người học, chưa nghe bởi người thử. Kịch bản thử là mở Hôm nay, nghe, sửa clap, mô tả thay đổi, mở lại. Ghi giây tới nghe, phút tới kết quả, điểm vướng và số lần trợ giúp. Mục tiêu 30 giây và 3–5 phút.
