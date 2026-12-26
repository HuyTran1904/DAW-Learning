# Đối chiếu V1 tại e7e3b93

GROUPS trong coach/studio_ui.py có 20 trang. coach.curriculum.SKILLS có 65 bài. Xem [chỉ mục điều khiển](CONTROLS.md) từ tools/v2_inventory.py cho cả thao tác ẩn. Mỗi hàng còn thiếu kiểm thử tương đương React cho toàn bộ hành vi liệt kê. Hai cột cuối chỉ ca đối chứng V1 của tests/browser_abx.py và tệp tương ứng trong frontend/e2e.

|Trang|Đích React|Đã có|Còn thiếu hoặc chưa xác minh|Trạng thái|Ca Edge V1|Playwright V2|
|---|---|---|---|---|---|---|
|Phòng học|/today|Nghe, tiếp tục bài và tìm trong Học tập|hỏi, tìm toàn Studio|Đang làm|questions|lesson, journey|
|Tổng quan|/progress|XP và lịch sử clap|tổng hợp toàn hồ sơ và kỹ năng|Đang làm|full|rewards|
|Buổi học đầu tiên|/learn/start|hồ sơ, mục tiêu, 10 bước, A/B, ZIP, ghi chú, mở lại|hiển thị lộ trình ngay trong buổi đầu, thử với FL Studio|Đang làm|full|starter|
|Lịch học ngày|/progress/calendar|gợi ý, quỹ ngày, thiết lập lịch|soát đề xuất và ôn|Đang làm|weekly|calendar|
|Gia sư sản xuất nhạc|/learn/tutor|—|hỏi đáp, nguồn, mô hình cục bộ|Chưa làm|full|—|
|Cây kỹ năng|/learn/:id|tiên quyết, checklist, ghi chú, mẫu, ôn|quản lý minh chứng, tài nguyên|Đang làm|capture|curriculum|
|Giáo trình của tôi|/learn/course|nhập CSV, đề cương, mở bài|xóa và quản lý đề cương|Đang làm|capture|projects|
|Luyện tai|/practice/ear|âm thanh, đáp án, lịch sử|nhại, thu âm, xen kẽ đầy đủ|Đang làm|full|practice|
|Khảo sát kiến thức|/learn/check|câu hỏi và bài nền|đối chiếu đủ 8 lĩnh vực qua UI|Đang làm|full|practice|
|Bài tập và tiến độ|/practice|beat, hợp âm, MIDI, mở lại|bàn phím thật, xuất stem, toàn bộ bài cũ|Đang làm|full|roll, studio|
|Audio Analyzer|/studio/analyze|WAV, đoạn, mức, phổ, lưu|FLAC/MP3 qua UI, mono, gia sư|Đang làm|long|analyzer|
|Chấm bài sản xuất|/studio/grade|—|nộp, tiêu chí, nguồn, xem lại|Chưa làm|full|—|
|Phân tích stem|/studio/stems|tệp, đo từng bè, cảnh báo|phát đồng bộ, A/B lặp|Đang làm|full|practice|
|So sánh tham chiếu|/studio/compare|A/B, ABX, cân mức, CSV|phổ, mốc gợi ý, ghi chú|Đang làm|full|compare|
|Lịch sử dự án|/studio/history|phiên bản, chênh lệch|mốc, ghi chú, xuất|Đang làm|full|analyzer|
|Portfolio|/studio/portfolio|hồ sơ, xuất và kiểm tra phiếu|xóa hồ sơ, lịch sử, bộ mẫu|Đang làm|full|projects|
|Tổng kết tuần|/progress/calendar|phút theo bài, mục tiêu, ghi chú ngày, CSV|phân bổ và đối chiếu tuần|Đang làm|weekly|journey, calendar|
|Tổng kết tháng|/progress/calendar|lịch và số phút|tổng hợp, so sánh tháng|Đang làm|full|calendar|
|Dữ liệu và quyền riêng tư|/profile|snapshot, restore riêng|pilot, cấu hình và kiểm tra mô hình hiện có|Đang làm|full|profile|
|Duyệt nhận xét|/profile/review|—|duyệt, xuất, mở ca|Chưa làm|full|—|

## Chuyển đổi

Tới P7g, chưa có hàng nào được xác nhận tương đương toàn bộ V1. Xem tests/test_classroom.py và frontend/e2e cho phạm vi kiểm tra. Các hành vi còn lại trong bảng vẫn cần đối chiếu.

V1 dùng Python 3.11, requirements-win311.lock và practice.sqlite3 cạnh app.py. start.cmd chạy Streamlit loopback. install.cmd và release_windows.py giữ nguyên. CI có thêm job classroom. API dùng DB riêng theo biến môi trường, bảng bổ sung, không ghi đồng thời từ V1. Trước chuyển thật phải đóng tiến trình ghi, backup SQLite, kiểm kê, phục hồi sang thư mục khác, mở lại bằng V1 và V2. Khi cần quay về, dừng V2 rồi chạy start.cmd trên thư viện tương thích. Không ghi snapshot cũ lên dữ liệu mới.
