# Đối chiếu V1 tại e7e3b93

GROUPS trong coach/studio_ui.py có 20 trang. coach.curriculum.SKILLS có 65 bài. Xem [chỉ mục điều khiển](CONTROLS.md) từ tools/v2_inventory.py cho cả thao tác ẩn. Mỗi hàng còn thiếu kiểm thử tương đương React cho toàn bộ hành vi liệt kê. Cột cuối là ca đối chứng V1 của tests/browser_abx.py.

|Trang|Đích dự kiến|Hành vi cần giữ|Trạng thái|Ca|
|---|---|---|---|---|
|Phòng học|today|nghe nhanh A/B, tìm không dấu, hỏi, mở tiếp|Chưa làm|questions|
|Tổng quan|progress|tổng hợp hồ sơ, kỹ năng|Chưa làm|full|
|Buổi học đầu tiên|learn/start|thiết lập, xuất dự án, tiếp tục|Chưa làm|full|
|Lịch học ngày|learn/day|mục tiêu, gợi ý, ôn|Chưa làm|weekly|
|Gia sư sản xuất nhạc|learn/tutor|hỏi đáp, nguồn, mô hình cục bộ|Chưa làm|full|
|Cây kỹ năng|learn/:id|tiên quyết, checklist, ghi chú, mẫu, minh chứng|Chưa làm|capture|
|Giáo trình của tôi|learn/course|nhập CSV, đề cương, mở bài|Chưa làm|capture|
|Luyện tai|practice/ear|âm thanh, đáp án, lịch sử|Chưa làm|full|
|Khảo sát kiến thức|learn/check|câu hỏi và đề xuất|Chưa làm|full|
|Bài tập và tiến độ|practice|beat, hợp âm, MIDI, bàn phím, xuất stem, khôi phục|Chưa làm|full|
|Audio Analyzer|studio|WAV/FLAC/MP3, đoạn, đo, phổ, mono, lưu, gia sư|Chưa làm|long|
|Chấm bài sản xuất|studio/grade|nộp, tiêu chí, nguồn, xem lại|Chưa làm|full|
|Phân tích stem|studio/stems|tệp, đo từng bè, cảnh báo|Chưa làm|full|
|So sánh tham chiếu|studio/reference|A/B, ABX, cân mức, đoạn, ghi chú|Chưa làm|full|
|Lịch sử dự án|studio/history|take, phiên bản, mốc, ghi chú, xuất|Chưa làm|full|
|Portfolio|studio/portfolio|hồ sơ, xuất phiếu|Chưa làm|full|
|Tổng kết tuần|progress/week|mục tiêu, phút theo bài, nhật ký|Chưa làm|weekly|
|Tổng kết tháng|progress/month|lịch và tổng hợp|Chưa làm|full|
|Dữ liệu và quyền riêng tư|profile|snapshot, restore, pilot, cấu hình|Chưa làm|full|
|Duyệt nhận xét|profile/review|duyệt, xuất, mở ca|Chưa làm|full|

## Chuyển đổi

Tới P5, các hàng Phòng học, Cây kỹ năng, Tổng kết tuần và Bài tập và tiến độ đã chuyển một phần. Xem tests/test_classroom.py và frontend/e2e cho phạm vi kiểm tra. Các hành vi còn lại trong bảng vẫn cần đối chiếu.

V1 dùng Python 3.11, requirements-win311.lock và practice.sqlite3 cạnh app.py. start.cmd chạy Streamlit loopback. install.cmd và release_windows.py cùng workflow Windows giữ nguyên cho đến P8. API sẽ dùng DB riêng theo biến môi trường, bảng bổ sung, không ghi đồng thời từ V1. Trước chuyển thật phải đóng tiến trình ghi, backup SQLite, kiểm kê, phục hồi sang thư mục khác, mở lại bằng V1 và V2. Khi cần quay về, dừng V2 rồi chạy start.cmd trên thư viện tương thích. Không ghi snapshot cũ lên dữ liệu mới.
