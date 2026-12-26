# DAW Learning 5.7 beta trên Windows

## Chạy và chọn cấu hình

Chạy `.\start-v2.cmd` từ thư mục dự án sau khi đã cài phụ thuộc và build frontend theo README. `api.preview` chỉ mở loopback ở 127.0.0.1:8765. Không mở phiên thứ hai nếu đang có ứng dụng giữ cổng. Chọn FL Studio trong hồ sơ đang dùng. Bắt đầu ở Studio → AI Coach hoặc Học tập → Làm bài nhạc đầu tiên.

- Mặc định tắt Ollama và MiniLM để dùng FTS5. Không tải model khi mở giao diện. Máy không có thư viện huấn luyện vẫn dùng được.
- Muốn thử AI tại máy, chọn mô hình đã cài. Chọn Chỉ CPU nếu gặp vấn đề hiển thị. Nút Cấu hình 4.0 chọn qwen2.5:0.5b, CPU và tắt xếp hạng MiniLM. Tắt Ollama để trở về chế độ ngoại tuyến. Thao tác này không hạ phiên bản ứng dụng hoặc đổi driver.
- Auto cho Ollama chọn thiết bị. Dòng vị trí mô hình phản ánh phân bổ bộ nhớ. Đọc [kết quả đo](MODELS.md) và [giới hạn hiển thị](DISPLAY.md) trước khi chạy GPU. Không bật các cờ diễn tập hoặc benchmark trong cấu hình hệ thống.

## Biên dữ liệu

Thành phần | Công việc | Cách kiểm lại
---|---|---
React, TypeScript, FastAPI | MixCoach gọi API cục bộ. api/coaching.py tách câu hỏi về khái niệm, tác vụ sáng tác và phân tích tệp. | Mở Studio, hỏi về hợp âm đảo. Thử lại khi tắt Ollama và kiểm nguồn.
Ý định và phiên | coach/music_request.py xác thực thao tác, api/turn36.py giữ giọng, mode, BPM và độ dài. Nốt và ví dụ nghe do mã nhạc lý tính. | Thử 4 ô Rê thứ, đổi Mi thứ, 8 ô và 80 BPM. Hai ví dụ nghe dài 24 giây mỗi bản.
Nguồn và quyền | coach/knowledge.py quản lý chỉ mục, coach/hybrid.py hỗ trợ xếp hạng tùy chọn. API kiểm lại quyền mở bài. | Xem [độ phủ và giới hạn](RETRIEVAL.md). Dừng dùng nguồn bị gỡ. Không dùng tập khóa để sửa thứ hạng.
Âm thanh | coach/studio_review.py và các hàm DSP độc lập giao diện. StudioReview hiện mốc, bằng chứng và phép nghe lại. | Chỉ so lần nộp cùng mục tiêu, phiên bản và thiết lập. Kiểm mốc MIDI bằng lưới và kiểm WAV ở cùng vùng. Không suy ra giọng thu từ MIDI.
Hồ sơ | CoachMemory lưu dữ liệu đã chọn trong localStorage của trình duyệt. Đổi cổng hay hồ sơ trình duyệt có thể đổi vùng lưu. submissionMetrics so những ngày có thể đối chiếu. | Lưu, mở tab khác, xóa và kiểm tab cũ không ghi lại mục tiêu đã gỡ. Một lần làm đúng chưa chứng minh thành thạo.
Sổ làm nhạc | FirstSong và api/song38.py trao đổi bản ghi có phiên bản. SQLite dùng tệp cùng đường dẫn thư viện thêm đuôi .songs.sqlite3. | Ghi chú rồi chuyển trang, chọn lưu, mở lại và kiểm phiên bản. Không lưu FLP. Cần chọn lại tệp để nghe.
Chuẩn bị train | .venv kiểm nguồn và quyền. .ml5 tách hẳn khỏi app. Chỉ train/dev đủ quyền được xuất cục bộ. Không có đường tự động đưa adapter vào Coach. | [Dữ liệu](DATA.md), [bằng chứng huấn luyện và khôi phục](GPU-READINESS.md), [nghe thử có đồng ý](PILOT.md).

## Khôi phục ứng dụng

Lưu bài, kết thúc phiên của chính mình và giữ bản sao nhất quán của cả thư viện lẫn sổ làm nhạc. Hồ sơ lưu trong trình duyệt là phần riêng. Giữ nguyên thư mục gốc. Nếu cần quay lại bản trước, dùng một thư mục khác với revision đã kiểm, môi trường và frontend build tương ứng, thử trên bản sao thư viện trước. Không ghi đè dữ liệu mới bằng cơ sở dữ liệu cũ. So sánh số phiên bản bài, lịch sử và khả năng mở lại. Khi chưa xác nhận tương thích, trở lại bản hiện tại và bản sao nguyên trạng. Không chuyển tệp âm thanh hoặc checkpoint ra ngoài.
