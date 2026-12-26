# Mốc 9.1 trước khi thay ứng dụng

25/12/2026 · HEAD f6f37c68c4b2923767990149dae70a64256fd03b. Chuyển từ feature/daw-learning-8-teacher-pc sang feature/daw-learning-10-audio-ux-overhaul. Duy nhất tài liệu yêu cầu 10.0 chưa theo dõi. Mã nguồn 4bb05670647f6bf7d5be04ca5417f875ad6b6b57cd4281b6716d2bc55bdf6740 khớp [lượt 9.1](../zero/9.1/checks.json). BASELINE_FILES.tsv kiểm kê 1.312 tệp Git bằng SHA-256, số dòng và các dấu hiệu cần rà. Đã quét tài liệu cũ, kiến trúc, kiểm thử và yêu cầu các đợt trước bằng chương trình, đọc các phần liên quan. Chỉ số từ khóa không xác nhận từng tính năng.

React 19 và TypeScript 5.9, Vite 7.3.8, FastAPI, SQLite, Python 3.11.9. v10baseline chạy web,diff,python trên thư viện tạm. Lint, kiểu, 68 Vitest, build và diff qua. frontend/dist 974.273 byte. Bản cùng mã ở 9.1 đã qua 3.632 Python và 706 Edge. Kết quả cũ chỉ dùng đối chiếu. Workflow windows-tests chạy 4 nhóm trên Windows nhưng push chỉ kích hoạt ở validation/accuracy-ux, giới hạn 20 phút lớp React thấp hơn thời gian chạy riêng 706 ca trên máy này.

Gọi backup rồi recover trên hai SQLite tạm, không chép tay. Trước có 1 bài nhạc, 1 lượt tự học, 1 lượt clap. Sau đều mất. test_restore_without_promoting từng tự chép sổ sau phục hồi. Kiểm lại bằng cách bỏ đường vòng trong bài kiểm và so đối tượng ở cả ba nơi. Lỗi giao diện ghi ở UI_UX_AUDIT.md.

v10baseline đã qua 3.632 ca Python trong 621,92 giây, hai cảnh báo. pcTime91 đo Edge headless 1366×768, đồng thời chạy pytest, tải Hôm nay 306 ms, tải lại Luyện tập 318 ms, nhấn Kick tới AudioBufferSourceNode.start 55,2 ms lần đầu và trung vị 2,3 ms năm lần tiếp. ScriptDuration 94,27 ms, JS heap 6.913.124 byte ở cuối. Chưa bao gồm độ trễ DAC.
