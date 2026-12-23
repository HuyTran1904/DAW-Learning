# Tiếp tục Coach PC

## 4.0 beta · feature/daw-learning-4-coach-pc · 23-12-2026

Đọc AGENTS.md, git status -sb, git log -3 và cuối QA-REPORT. 437bd40 tích hợp các chế độ, 28f8072 sửa hủy tại api/main.py và xác nhận lại tools.live_cancel35. Lộ trình ở coach/labs37.tsv, sổ ở api/song38.py và frontend/src/FirstSong.tsx, bài kiểm ở tests/test_review39.py. Dùng `start-v2.cmd` rồi mở /learn/song. Phiên thử do đợt này mở đã đóng. Không đụng phiên có trước, không push.

Bằng chứng .local-grading/road40/4.0/*/steps.jsonl, head.txt và results. Kiểm lại bằng `.venv/Scripts/python -m tools.road40 4.0 review web,edge,diff` và `.venv/Scripts/python -m tools.road40 4.0 suite catalog,python`. Lượt checkPC40 đỏ một ca recovery trong 141 ca. recoveryPair40 sau sửa qua 10/10. Hai kiểm toán lock40 và lockFL40 FAIL, MRR 0,8911 và 0,8811, FL trượt cả Hit@1. Không dò câu hay nhãn held. Không đổi mặc định. Cần thêm câu phát triển mở và bộ FL đã được người độc lập đối chiếu trước khi tối ưu tiếp.

Chưa có người xác nhận nguồn và 35 bài, pilot 0/12, chưa xuất qua FL Studio thật. Gói và cách duyệt ở cuối TEACHER. D chưa có model thứ hai. WSL chỉ có docker-desktop và daemon không chạy, Linux NOT_RUN. Không có dữ liệu được phép train. Xem BUGS và EVALUATION trước khi gỡ trạng thái beta.

## Nhật ký ở các mốc cũ

## Sau 3.9 · feature/daw-learning-4-coach-pc
Tiếp tục 4.0 đo A/B/C, chỉ có Qwen và MiniLM. Xem tiêu chí đã chọn ở EVALUATION. Chưa có người duyệt hoặc bài thật đồng ý. Preview đã dừng. Đọc AGENTS.md, git status -sb, git log -3 và QA-REPORT. Log tại .local-grading/road40/3.9/ theo nhãn, xem steps.jsonl và head.txt. Dùng .venv/Scripts/python -m tools.road40 3.9 repeat web,edge,diff để kiểm PC. Chưa đẩy mã. Giữ nguyên cổng khóa và dữ liệu cá nhân.

## Sau 3.8 · feature/daw-learning-4-coach-pc
Kiểm 3.9 tests/test_review39.py, gói thẩm định và giao diện. Không còn phiên live38. Để nguyên tiến trình trước khi nâng cấp. Đọc AGENTS.md, git status -sb, git log -3 và QA-REPORT. Log tại .local-grading/road40/3.8/ theo nhãn, xem steps.jsonl và head.txt. Dùng .venv/Scripts/python -m tools.road40 3.8 repeat web,edge,diff để kiểm PC. Chưa đẩy mã. Giữ nguyên cổng khóa và dữ liệu cá nhân.

## Sau 3.7 · feature/daw-learning-4-coach-pc
Tiếp tục luồng lưu bài đầu tiên 3.8 ở api/song38.py. Không có preview 3.7 chạy nền. Chưa có duyệt chuyên gia. Đọc AGENTS.md, git status -sb, git log -3 và QA-REPORT. Log tại .local-grading/road40/3.7/ theo nhãn, xem steps.jsonl và head.txt. Dùng .venv/Scripts/python -m tools.road40 3.7 repeat web,edge,diff để kiểm PC. Chưa đẩy mã. Giữ nguyên cổng khóa và dữ liệu cá nhân.

## 3.6 → 3.7 trên feature/daw-learning-4-coach-pc
ed01cb3 thêm trạng thái hội thoại ngắn, bản nháp hợp âm và A/B. Đọc AGENTS.md và git status. full36, pc36 trong .local-grading/road40/3.6 đã qua 2632 Python, 131 Edge. Không sửa nguồn theo kết quả held. gate36 và gateFL36 trả 1 do không đủ điểm, xem EVALUATION. Chuyển sang 3.7, kiểm kê lộ trình và nguồn đang có, tạo bài đặc thù và audio/MIDI từ cùng bản nhạc. Sau đó 3.8, 3.9, 4.0. Không trộn dữ liệu thật.

## Nhánh feature/daw-learning-4-coach-pc · 2026-12-23
Đọc docs/DAW-Learning-3.5.1-4.0-Codex-AI-Coach-PC.md và Git. dbfc5af khớp origin lúc bắt đầu. Không push, không thêm ba prompt vào Git. Đã lưu 6773304, 79a45a4. Chạy .venv/Scripts/python -m tools.road40 3.5.1 label catalog,python hoặc web,edge,diff. Mỗi lượt tạo thư mục riêng .local-grading/road40/<bản>/<mốc>-<label>. Xem steps.jsonl. Lệnh probe tools.preview40 chạy ứng dụng và đóng sau khi thử. baseline351 2596 qua. edge351b chạy trên build trước sửa role status, cần kiểm lại Analyzer. 3.6 có api/turn36.py, coach/practice_score.py, tests/test_dialogue36.py. Giữ bản đối chiếu mặc định và --daw "FL Studio". Chỉ chạy held sau khi chốt thuật toán, đọc duy nhất audit tổng hợp. Sau 3.6 tiếp tục 3.7–4.0. Không thay đổi hồ sơ thật.

## Trạng thái 3.5

Mã ứng dụng 4d229e9 trên feature/daw-learning-3-3-teacher-pc. Xem git status, git diff, git log, đầu STATUS.md và QA-REPORT.md. Hai prompt chưa theo dõi nằm ngoài commit. FL Studio mặc định. PC, không mobile. Bản thử 8839 dùng .local-grading/road35/chordPreview23. Không dùng thư viện cá nhân để kiểm thử. Tách DAW_LIBRARY, DAW_KB, TEMP và TMP cho mỗi nhóm mới. Giữ nguyên log trước.

1. P3 còn FAIL vì MRR@5 0,8911 thấp hơn 0,90. Hai chỉ số Hit đã đạt. Xem số tổng hợp chordGate23/audit-held.log và fastMini23/serving_probe35-held.log. Không xem câu, nhãn hoặc lời giải từng mục held, sửa bộ đóng băng, hạ ngưỡng hoặc mở rộng quyền nhúng. Bộ fresh đã dùng phát triển. Cần câu hỏi mở mới có xác nhận nguồn độc lập, đặc biệt khi người học diễn tả hiện tượng mà không biết thuật ngữ. Phân biệt không sinh ứng viên với chọn sai trong năm nguồn và kiểm lại nguồn chính được dùng khi trả lời.
2. Đã kiểm 174 tệp Python. Bộ mở bổ sung tests/teaching_hearform35.tsv và tests/teaching_studiorequests35.tsv. Dùng tools.knowledge35 từng tập rồi tools.check_retrieval35 với thư mục trống. Mã thoát 1 cho held báo chưa đạt. Kiểm MiniLM bằng tools.serving_probe35 với .local-grading/road35/deps trong PYTHONPATH và .local-grading/road35/minilm. Không so tốc độ giữa các lượt có tải khác nhau như cùng điều kiện.
3. P2 và P4–P8 chờ xác minh độc lập về nguồn, kiến thức và trải nghiệm dạy qua nhiều ngày. Kiểm xuất WAV và MIDI trên FL Studio khi có ứng dụng. Với đỉnh nội suy sát biên, xem tools.peak_reference35 và EVALUATION.md. Khi đổi bài nghe, kiểm tests/test_ninth35.py, frontend/e2e/active-recall35.spec.ts, aural35.spec.ts, recording35.spec.ts và tools.study_navigation35. Dùng đường dẫn mới cho PC_STAGE. Trong PowerShell, truyền --grep '@pc' có nháy.
4. P9 chờ người học và giáo viên tự chấm .local-grading/road35/chordReview23/index.html. Dùng tools.review_dialogues35 với chordReview23/review, --sheet và --compare theo TEACHER.md. Không trộn bộ cũ. Hai bản trống ở chordSheet23 chỉ dùng kiểm lưu và khôi phục. P10 chưa phát hành. Không đẩy GitHub.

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

## Lịch sử bộ mở trên f21f53b, đã kiểm lại ở quotesCards23
midiLessonFinal/concepts.log có một trường hợp mục tiêu ngắn thay bộ tiếng trống xếp sau thao tác về clip và tám câu nhắc lời giảng không đủ điều kiện xuất hiện. Xác minh độ đặc hiệu của câu hỏi ngắn trong ngữ cảnh trước khi cân nhắc mở rộng. Giữ kiểm tra thời gian, dữ liệu cá nhân, sản phẩm và quyền nguồn.
