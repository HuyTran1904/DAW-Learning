# Tiếp tục Coach PC

## Trạng thái 3.5

Mã ứng dụng f21f53b trên feature/daw-learning-3-3-teacher-pc. FL Studio là DAW chính. Trước khi sửa, kiểm tra git status, git diff, git log, STATUS.md và các kết quả cuối QA-REPORT.md. Giữ nguyên hai prompt ngoài commit. Bản chạy cổng 8832 dùng .local-grading/road35/recallPreview. Khi khởi động lại tạo thư mục mới cho DAW_LIBRARY và DAW_KB. Không dừng các phiên có thể chứa dữ liệu chưa lưu.

1. P3 FAIL. Dùng duy nhất báo cáo tổng hợp midiFinalGates/audit-held.log và midiFinalMini/serving_probe35-held.log trong .local-grading/road35. Hit@1 126/150, Hit@3 138/150, MRR 0,8778. Cần đồng thời 85%, 92%, 0,90. Có 12 nguồn chính xác nằm hạng 2–5, bảy vắng dù có kết quả và năm truy vấn rỗng. Tạo câu hỏi mới tách biệt để đánh giá khả năng tìm ứng viên và xếp hạng. Không đọc từng câu, nhãn hoặc phản hồi held, không điều chỉnh ngưỡng. Không đổi quyền vector. Bộ fresh đã dùng cho phát triển.
2. Trên bộ mở, thử các câu FL Studio không dấu nhập nhằng giữa thử thao tác và thu thật. Giữ “thu MIDI” là ghi nốt khi thiếu ngữ cảnh. Kiểm tests/test_record_intent35.py, tests/test_concept_index35.py và tests/test_paraphrases35.py. Kiểm hồi quy phủ định, ký hiệu, yêu cầu đo cá nhân và thu hồi nguồn trước khi mở rộng đối sánh. Không coi việc tìm lại nguyên văn là điểm đánh giá độc lập.
3. P4–P8 tiếp tục xác minh nội dung và chất lượng qua nhiều buổi thực hành. Giữ 220 thẻ FL Studio và 151 cặp nghe. Kiểm API contract, tools.study_navigation35, recording35, personal-review35 và active-recall35 khi đổi Coach. Dùng .venv/Scripts/python và npm.cmd --prefix frontend, tách log mới, thư mục PC_STAGE ngắn cho Edge. MiniLM dùng .local-grading/road35/deps trong PYTHONPATH và .local-grading/road35/minilm.
4. P9 chờ người học và giáo viên độc lập. Dữ liệu hội thoại midiFinalReview/review và phiếu midiReviewPC/index.html. Chỉ xử lý phiếu do từng người đánh giá thực sự cung cấp. Xem TEACHER.md. Hai tệp blank trong midiReviewPC chỉ kiểm tra lưu phiếu trống. Không đưa vào kết quả người dùng. P10 chưa phát hành. Không đẩy GitHub.

## Lịch sử trước f21f53b

Nhánh feature/daw-learning-3-3-teacher-pc. FL Studio là DAW chính trên PC. 811d414 bố cục, 04fa1de mixing, ac6740f 16 bài nhịp và 675513b sơ đồ nghe nhịp. 9b61240 thêm NewTone, Pitcher và kiểm tra điều hướng. Kiểm tra git status, git diff, git log và cuối STATUS.md trước khi tiếp tục. Giữ hai prompt gốc ngoài commit. Không đọc câu hay nhãn của held. Dùng .venv/Scripts/python và npm.cmd --prefix frontend. Tách DAW_LIBRARY, DAW_KB và PC_STAGE, tạo thư mục log mới trong .local-grading/road35.

- P2 đủ số lượng 500/500 và tám bài bổ trợ. 508 thẻ, 396 URL, 17 nhà xuất bản chính, 59 bài được phép nhúng. Chờ rà soát độc lập độ đúng của nguồn và cách dạy.
- P3 FAIL. Held 125/150 đầu, 137/150 trong ba, MRR 0,8711. Nguồn đầu 124 đúng, 20 khác, 6 thiếu. Cần Hit@1 ít nhất 85%, Hit@3 ít nhất 92% và MRR ít nhất 0,90. Tiếp tục bằng câu hỏi độc lập của người mới, theo dõi nhầm lẫn giữa nêu tên công cụ và muốn đánh giá bản thu. Không dùng kết quả mở lại thẻ thay cho truy vấn mở. Không đổi mặc định FTS5 theo 20 câu MiniLM.
- P4–P8 IN_PROGRESS. 151 cặp nghe theo yêu cầu, 94 cặp FL Studio. Giữ sơ đồ nhịp, cao độ và bố cục ẩn khi nghe mù. Dùng python -m api.contracts sau mọi thay đổi kiểu API. Chạy python -m tools.study_navigation35, tests/test_fl_rhythm35.py, tests/test_fl_vocal35.py và các bộ tín hiệu tương ứng. Các ca PC liên quan gồm fl-vocal35, fl-rhythm35, fl-main35, fl-mix35, fl-arrangement35 và aural35. Kiểm tra bằng Edge cả ngoại tuyến và Ollama sau khi build.
- P9 cần người học và giáo viên thẩm định. Phiếu chưa chấm nằm ở .local-grading/road35/beatReview/page/index.html cùng dữ liệu trong .local-grading/road35/beatReview/review. beatReviewAudit đã kiểm tra hiển thị mà không nhập điểm. Không điền phiếu thay họ. P10 chưa thể phát hành. Không đẩy GitHub. Hạn chế chạy toàn bộ PC 2 worker cùng Python và Ollama. Nếu có timeout, kiểm tra log, chạy lại riêng với ngưỡng cũ.
- Bản thử tách biệt http://127.0.0.1:8830/studio/analyze ở .local-grading/road35/beatPreview. Xem beatFull0–3, loopReleasePC, loopReleaseUI, beatCompactPC, beatNav, beatEval/check.log, beatMini và beatReview. Mốc 025a5ab thêm 10 bài nghe, bf5735f chọn DAW và phát theo phách, chỉ mục ee04976bcf94. 0303c9b hỗ trợ lời dẫn, a01e283 phát chuỗi nốt nhập. Khi sửa hội thoại chạy thêm tests/test_lesson_requests35.py, tests/test_natural_requests35.py và python -m tools.study_navigation35.
- P3 đã đối chiếu MiniLM trên đủ 150 câu mỗi tập. Không có nguồn đích nào trong bộ này được phép nhúng. Ưu tiên kiểm tra từ đồng âm tiếng Việt với các yêu cầu thực hành mới từ người học FL Studio, phân biệt tên công cụ, hành động và yêu cầu đánh giá bài nộp. Đo lại bằng tools.serving_probe35 và cổng chính thức. Giữ riêng bộ FL Studio đánh giá vector. Không đọc từng câu, nhãn hoặc bản trả lời held. Không dùng fresh để xác nhận độc lập. Giữ nguyên ngưỡng, quyền embedding, cấu hình máy chính và hai prompt gốc.

Khi thay đổi lặp phách, kiểm tra tests/test_fl_editing35.py, tests/test_editor_choice35.py, npm.cmd --prefix frontend run test:unit và hai file fl-editing35.spec.ts, fl-rhythm35.spec.ts. Thử bật/tắt sau nhiều vòng với cả tốc độ chậm. Tiếp tục đánh giá câu hỏi mở trên FL Studio. Kiểm tra trường hợp mô tả quy trình dùng nhiều phần mềm liên tiếp, vì bộ chọn hiện chỉ hỗ trợ ba tên DAW rõ ràng.

Tiếp tục từ 8b48d90 với các câu hỏi thực hành mới về FL Studio. Đã kiểm tra lặp riêng phách và tắt lặp ở bản này. Xem loopReleasePC và beatCompactPC trước khi chạy lại.

Mốc ce794eb tách đánh giá cá nhân. Chạy bằng thư viện riêng transferPreview trên 8831. Dùng PC_STAGE dạng tiền tố ngắn cho các bài Edge cũ. Đặt PYTHONPATH tới .local-grading/road35/deps khi chạy MiniLM. Bộ mới gồm test_personal_review35, test_editor_choice35 và personal-review35.spec.ts.

## Sau 85a16cb · 2026-12-22
Ưu tiên P3. Đo độ bao phủ trước khi xếp hạng trên câu hỏi mở mới do người học FL Studio đặt hoặc bài phát triển tách biệt. Phân biệt mất ứng viên do định tuyến quá sớm, giới hạn phần mềm, đối sánh cụm từ và ngưỡng chọn kết quả bằng dữ liệu phát triển. Kiểm thử trước khi sửa. Không dùng held làm dữ liệu phát triển, không đổi ngưỡng. Chỉ đọc tổng hợp transferEval/audit-held.log và transferDiagnosis/serving_probe35-held.log trong .local-grading/road35. Xem EVALUATION.md. P4–P8 còn mở, P9 cần người và P10 chưa sẵn sàng. Bản FTS5 trên 8831 dùng thư viện riêng transferPreview. 85a16cb đã chạy riêng qua transferOptPC và transferRegression. Giữ cả hai prompt gốc ngoài commit.

Bộ mở tests/teaching_phraselength35.tsv và test_concept_index35.py đã qua. Xem phrasePublic/concepts.log về 1.966 tên cụm công khai để phân biệt lỗi do từ đồng âm và định tuyến quá sớm. Không dùng kiểm tra tên làm số liệu độc lập.

Đã kiểm lịch ôn với tests/test_recall_schedule35.py, frontend/e2e/active-recall35.spec.ts. Dùng python -m api.contracts khi đổi Advice. Đọc thêm QA-REPORT.md. Xem test_concept_index35 và tests/teaching_contextwords35.tsv khi đổi nhận dạng tiếng Việt.

## Ghi chú bộ mở trên f21f53b
midiLessonFinal/concepts.log có một trường hợp mục tiêu ngắn thay bộ tiếng trống xếp sau thao tác về clip và tám câu nhắc lời giảng không đủ điều kiện xuất hiện. Xác minh độ đặc hiệu của câu hỏi ngắn trong ngữ cảnh trước khi cân nhắc mở rộng. Giữ kiểm tra thời gian, dữ liệu cá nhân, sản phẩm và quyền nguồn.
