# Tiếp tục Coach PC

## Trạng thái 3.5

Nhánh feature/daw-learning-3-3-teacher-pc. FL Studio là DAW chính trên PC. 811d414 bố cục, 04fa1de mixing, ac6740f 16 bài nhịp và 675513b sơ đồ nghe nhịp. 9b61240 thêm NewTone, Pitcher và kiểm tra điều hướng. Kiểm tra git status, git diff, git log và cuối STATUS.md trước khi tiếp tục. Giữ hai prompt gốc ngoài commit. Không đọc câu hay nhãn của held. Dùng .venv/Scripts/python và npm.cmd --prefix frontend. Tách DAW_LIBRARY, DAW_KB và PC_STAGE, tạo thư mục log mới trong .local-grading/road35.

- P2 đủ số lượng 500/500 và tám bài bổ trợ. 508 thẻ, 396 URL, 17 nhà xuất bản chính, 59 bài được phép nhúng. Chờ rà soát độc lập độ đúng của nguồn và cách dạy.
- P3 FAIL. Held 125/150 đầu, 137/150 trong ba, MRR 0,8711. Nguồn đầu 124 đúng, 20 khác, 6 thiếu. Cần Hit@1 ít nhất 85%, Hit@3 ít nhất 92% và MRR ít nhất 0,90. Tiếp tục bằng câu hỏi độc lập của người mới, theo dõi nhầm lẫn giữa nêu tên công cụ và muốn đánh giá bản thu. Không dùng kết quả mở lại thẻ thay cho truy vấn mở. Không đổi mặc định FTS5 theo 20 câu MiniLM.
- P4–P8 IN_PROGRESS. 141 cặp nghe theo yêu cầu, 84 cặp FL Studio. Giữ sơ đồ nhịp, cao độ và bố cục ẩn khi nghe mù. Dùng python -m api.contracts sau mọi thay đổi kiểu API. Chạy python -m tools.study_navigation35, tests/test_fl_rhythm35.py, tests/test_fl_vocal35.py và các bộ tín hiệu tương ứng. Các ca PC liên quan gồm fl-vocal35, fl-rhythm35, fl-main35, fl-mix35, fl-arrangement35 và aural35. Kiểm tra bằng Edge cả ngoại tuyến và Ollama sau khi build.
- P9 cần người học và giáo viên thẩm định. Phiếu chưa chấm nằm ở .local-grading/road35/amDialogues/page/index.html cùng dữ liệu trong .local-grading/road35/amDialogues/review. amReviewAudit đã kiểm tra hiển thị mà không nhập điểm. Không điền phiếu thay họ. P10 chưa thể phát hành. Không đẩy GitHub. Hạn chế chạy toàn bộ PC 2 worker cùng Python và Ollama. Nếu có timeout, kiểm tra log, chạy lại riêng với ngưỡng cũ.
- Bản chạy thử cách ly http://127.0.0.1:8821/studio/analyze ở .local-grading/road35/finalReady500. 01a2d91 và 3f63c0b lưu bài sáng tác và thể loại. 9bf19f2 hỗ trợ ngữ cảnh thể loại và phân biệt hát không dấu với hi-hat. Xem finalFull500part0–3, finalEdge500, finalHttp500, finalModel500, genreReopen500, localMini500 và finalEval500/check.log. Chỉ dùng kết quả tổng hợp với held. Giữ nguyên ngưỡng và mọi bộ câu hỏi đã đóng băng.

Tiếp tục với diễn đạt tự nhiên khi người học chưa biết tên nút FL Studio hoặc thuật ngữ nhạc lý. Dùng dữ liệu mở. Không xem câu hoặc nhãn held. Chạy lại tools.study_navigation35 khi thay đổi cách xử lý lời dẫn.
