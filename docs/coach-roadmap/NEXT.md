# Tiếp tục Coach PC

## Trạng thái 3.5

Nhánh feature/daw-learning-3-3-teacher-pc. Mốc trước lát gần nhất 5c29a8a. Xem git status, git diff và phần cuối STATUS.md. Hai prompt docs/UPGRADE.md và docs/DAW-Learning-3.0.1-3.3-Codex-AI-Coach-PC.md nằm ngoài commit. Mọi log mới ở .local-grading/road35/. Chạy PowerShell tại root với .venv/Scripts/python và npm.cmd --prefix frontend, đặt DAW_LIBRARY, DAW_KB và PC_STAGE riêng cho từng lượt. Không thay đổi dữ liệu thật.

Đọc bảng đầu STATUS và phần cuối QA-REPORT, DATA-COVERAGE, EVALUATION, MODEL-BENCHMARK. Xem git log -6, git status -sb, git diff. P2 tiếp tục mở rộng nguồn được phép, 175 bài tập, 167 bài khớp chỉ tiêu và 8 bài bổ trợ. Chạy tools.coverage35 và phân loại từng mục mới. Xác minh độc lập cấp tổ chức, còn thiếu 333 bài theo phân bổ. P3 FAIL 119/150, 131/150, 0,8311 ở preciseEval. Không dựa vào nhãn held khi cải tiến. P4–P8 cần thẩm định lập luận, tính hữu ích với người mới, hồ sơ qua nhiều ngày và đánh giá riêng mật độ nhạc cụ khi có stem. P9 pilot35/DAW-Learning-PC-listening.zip có 2 phiếu trống, không chia sẻ organizer-only.json. Chưa nghiệm thu bên ngoài. P10 chưa phát hành. Giữ cổng 8765, 8766 và hai tệp prompt. Preview 8767 dùng riêng .local-grading/road35/preview. Không có thay đổi quyền embedding hay mặc định FTS5.
