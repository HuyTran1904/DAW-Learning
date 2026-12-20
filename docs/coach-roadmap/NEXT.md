# Tiếp tục Coach PC

## Trạng thái 3.5

Nhánh feature/daw-learning-3-3-teacher-pc. Mốc trước lát gần nhất 9a99c97. Xem git status, git diff và phần cuối STATUS.md. Hai prompt docs/UPGRADE.md và docs/DAW-Learning-3.0.1-3.3-Codex-AI-Coach-PC.md nằm ngoài commit. Mọi log mới ở .local-grading/road35/. Chạy PowerShell tại root với .venv/Scripts/python và npm.cmd --prefix frontend, đặt DAW_LIBRARY, DAW_KB và PC_STAGE riêng cho từng lượt. Không thay đổi dữ liệu thật.

Đọc QA-REPORT, DATA-COVERAGE, MODEL-BENCHMARK, EVALUATION, BUGS. P2 còn tối thiểu 330 bài, 3 đơn vị và thẩm định độc lập. Không thử vượt 403 rb-pino hay nhập PDF rb-toledo khi chưa xác minh. P3 ưu tiên thử truy xuất khác trên bộ phát triển độc lập mới, giữ riêng nhãn held và chỉ dùng 59 bài có quyền embed. P4–P8 tiếp tục liên kết hồ sơ với bài nộp qua nhiều buổi có đồng ý, đánh giá rubric và khả năng giảng dạy. P9–10 chưa đủ chuẩn phát hành. Chạy lại toàn bộ PC gồm ca lý thuyết sau lần thay đổi kế. Bản thử 8767 tách dữ liệu, giữ phiên ngoài phạm vi trên 8765 và 8766. Không đẩy main.
