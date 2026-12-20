# Tiếp tục Coach PC

## Trạng thái 3.5

Nhánh feature/daw-learning-3-3-teacher-pc. Mốc trước lát gần nhất 064f224. Xem git status, git diff và phần cuối STATUS.md. Hai prompt docs/UPGRADE.md và docs/DAW-Learning-3.0.1-3.3-Codex-AI-Coach-PC.md nằm ngoài commit. Mọi log mới ở .local-grading/road35/. Chạy PowerShell tại root với .venv/Scripts/python và npm.cmd --prefix frontend, đặt DAW_LIBRARY, DAW_KB và PC_STAGE riêng cho từng lượt. Không thay đổi dữ liệu thật.

P2 còn thiếu 320 bài theo 11 nhóm. P3 còn thiếu Hit@1 và MRR. P9 cần thẩm định độc lập. Xem EVALUATION và DATA-COVERAGE.

### Tiếp tục theo thứ tự

1. Xem git status -sb, git diff, git log và phần đầu STATUS.md. Không thay đổi hai prompt gốc hay dữ liệu cá nhân. Bản xem trước tại http://127.0.0.1:8768/studio/analyze dùng .local-grading/road35/renderServe và chỉ mục 363a391b6cf6. Kiểm tra tiến trình đang chạy trước khi dùng lại cổng.
2. P2 ưu tiên FL Studio và MIDI còn thiếu 61 bài, groove 38, mixing 38, sáng tác 34. Xác minh từng mục tiêu riêng và quyền. Giữ 8 bài kỹ thuật ngoài chỉ tiêu, xác minh độc lập 15 đơn vị. Chạy tools.coverage35 sau mỗi lượt. Không tự bật embedding ở các bài mới.
3. P3 FTS5 mặc định. Đặt câu phát triển độc lập trước khi sửa. Không dùng câu hoặc đáp án held để điều chỉnh. Chỉ mục cuối 126/150, 138/150, 0,8778. Kiểm tra cả nguồn trong câu trả lời. Không dùng fresh làm tập nghiệm thu mới.
4. P4–P8 tiếp tục kiểm tra các yêu cầu sửa bài nhiều lượt, tình huống cần chẩn đoán và tiến bộ nhiều ngày. Không mặc định Qwen 0.5B đủ năng lực. Tách đo đạc khỏi diễn giải và tự đánh giá.
5. P9 phiếu trống renderReview/index.html đã thử trên Edge, phản hồi gốc renderDialog/review. Chỉ ghi kết quả thực của giáo viên và người mới. P10 chưa phát hành, không tự merge hay đẩy nhánh.
