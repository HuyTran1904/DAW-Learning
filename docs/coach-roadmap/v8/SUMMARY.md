# DAW Learning 8.0 beta trên PC

Bản kiểm thử c845f4296503aea6f6e7d63fe6f2279d09390008 trên feature/daw-learning-8-teacher-pc. Giữ nguyên dữ liệu học. Chạy từ gốc bằng `.\start-v2.cmd`. FL Studio là mặc định. Chọn Dùng Ollama trên máy, Qwen 4B và Chỉ CPU khi muốn thử trợ giúp. Có thể tắt. Không dùng dịch vụ trả phí.

## Cách thử

1. Vào Studio → Phân tích âm thanh. Hỏi “Hợp âm D9 gồm những nốt gì?” rồi xem câu hỏi tự kiểm, nguồn và thông tin suy luận.
2. Hỏi “Viết vòng hợp âm R&B 4 ô Rê thứ 88 BPM”, tiếp theo “Cho mình thử ở 92 BPM nhưng đừng lưu”. Kiểm bản gốc vẫn ở 88 BPM. Chọn Nốt màu để nghe C và C7 ở ô cuối.
3. Mở Làm bài nhạc đầu tiên với Trap, chọn bài MIDI 4 ô, tải đề và đích, kiểm tempo 120 BPM riêng. Nộp A và B để xem phách 4 ô cuối. Bấm Tại sao hoặc lưu số đo để ôn.

## Điều kiện phát hành

7 cổng kỹ thuật đạt. Truy xuất kín FAIL, 7 cổng còn BLOCKED. MRR@5 kín chung 0,8911 và FL 0,8811, ngưỡng 0,90. Kết quả mở được báo riêng trong RETRIEVAL.md. Không gắn nhãn hoàn tất hoặc thuê GPU.

Python 3.226, unit 54 và Edge 192 ca đạt trên cùng commit. Sáu ca có điều kiện bổ sung kiểm UI với model và mất model. Log phát triển và kiểm định độc lập không cộng dồn. Model hoạt động thật, 8 lượt áp dụng trên giao diện. Bộ đối chứng có 104 lượt suy luận, 94 lượt áp dụng, không thay đổi số ca đúng so với tắt. Cần thẩm định sư phạm riêng.

Lô đầu thiếu 100 mẫu. Train/dev/test hiện 0/0/0. Duyệt tại desk77b 3ca97f, bảng giáo viên claims73 8693c9 và panel73b 7a304a. Không có phiếu người thật, không tạo bằng chứng thay. Xem DATA-STATUS, REVIEW, SOURCES, READINESS, RUNBOOK và NEXT.
