# Coach PC · Trạng thái nghiệm thu

**Chưa phát hành.** Xem bảng 3.3.1–3.5 và nhật ký cuối tệp. [Thay đổi và vận hành](RELEASES.md) · [Hướng dẫn học](TEACHER.md) · [Kho nguồn](KNOWLEDGE.md) · [Kết quả](EVALUATION.md) · [Tiếp tục](NEXT.md).

## 3.3.1–3.5 trên PC

| Giai đoạn | Trạng thái | Kết quả và giới hạn |
|---|---|---|
| P0–P1 | PASS các lỗi đã tái hiện | Baseline 2553db1, sửa lỗi trong f1c9b81. Kiểm thử cách ly, tính thời gian và giữ nguyên dữ liệu người học. |
| P2 | IN_PROGRESS | 172 bản ghi, 159 bài có trường giảng dạy, 156 URL của bài, 8 tên nhà xuất bản. Mục tiêu 500/15. Chưa có người thẩm định. |
| P3 | FAIL | 119/150 Hit@1, 131/150 Hit@3, .8311 MRR@5. MiniLM chạy thật trên phần được phép, mặc định vẫn dùng FTS5. |
| P4–P5 | IN_PROGRESS | Có lập bài giới hạn theo nguồn qua Ollama và ngắt yêu cầu. Hội thoại kiểm tra theo lượt, chưa xác nhận mọi diễn giải đủ căn cứ. |
| P6–P8 | IN_PROGRESS | Tự đánh giá, ôn, hồ sơ, bài tập theo trình độ, phân tích MIDI và giao diện PC. Còn thiếu tích hợp lịch sử bài nộp qua nhiều ngày, rubric thể loại đầy đủ và thẩm định thực tế. |
| P9–P10 | FAIL / BLOCKED | Bộ 300 câu chưa đạt. Kiểm thử tự động không thay cho giáo viên và người mới đánh giá độc lập. Chưa phát hành. |

## Bảng lịch sử ở 7cc0d64

| Nhóm | Trạng thái | Điểm còn mở |
|---|---|---|
| P0 | PASS | Dùng lại fixture và snapshot tách biệt. |
| 3.0.1-A/B/C | PASS các lỗi tái hiện | Chưa đủ bằng chứng loại hết mốc nhiều nghĩa và mọi biến thể của tiếng Việt. |
| 3.1-A | IN_PROGRESS | 51 bài đủ trường mới, 113 bản ghi tìm kiếm. Chưa đủ 500 bài hay xác minh 15 nhà xuất bản độc lập. |
| 3.1-B | FAIL | Fresh 42/60 và 44/60. Không bật hybrid. Embedding thật BLOCKED vì thiếu model và quyền. |
| 3.2-A/B | IN_PROGRESS | Lượt hỏi model giới hạn ở câu hỏi phản tư. Còn thiếu diễn giải tự do được kiểm chứng, kết quả ABX sau khi nộp theo lượt, lịch ôn tự động và lịch sử kỹ năng. |
| 3.3-A/B/C/D | IN_PROGRESS | Có kiểm tra theo dữ liệu thật hoặc bài tự viết. Thiếu rubric đầy đủ, ước lượng trôi theo thời gian, biến đổi phối khí, so vị trí vào câu, kiểm tra bài người thật. |
| Mục 8 | FAIL | Dưới ngưỡng retrieval, chưa chấm mức hỗ trợ hành động. Người nghe độc lập NOT_RUN. |

## Bằng chứng ở 7cc0d64

Commit ứng dụng 7cc0d64 qua 974 kiểm thử Python, 13 FE unit và 63 Edge PC. Ca bổ sung về sao lưu và cách ly hai tab chạy riêng 1/1. Xem [ca truy xuất](cases.csv), [hội thoại](turns.csv), [manifest và độ phủ](inventory.json), [thời gian](perf.json). Không dùng các con số này để suy ra tỷ lệ hoàn thành roadmap.

## Nhật ký

- 5f99858 + diff · P0 IN_PROGRESS · Windows Py 3.11.9 Node 22.22. Baseline git archive 5f99858, .local-grading/road33/base/results.txt, pytest -q 849 pass. 3.0.1 A–C FAIL trước sửa · tests/test_teacher.py 38 fail 25 pass, Edge teacher-pc 1366 giây 1 sai, đóng B vẫn gửi 1024088 thay vì 512044 byte, Pattern 2 trả EQ 2. Tiếp theo · Sửa coach/intent.py, api/mix_coach.py, api/coaching.py, MixCoach.tsx. Chạy lại regression và kiểm tra Edge.

- 5f99858 + diff · 3.0.1-A PASS có giới hạn · coach/intent.py và api/mix_coach.py chọn mốc trước decode. pytest tests/test_teacher.py tests/test_mix_coach.py -k 'not intent' 40 pass 28 deselect, marker.txt. Chưa xác nhận UI. Tiếp theo · Kiểm tra B và nguồn trên Edge, hồi quy toàn bộ.

- 5f99858 + diff · P0 PASS baseline 5f99858 Windows Edge 54/54, FE 13/13, Python 849/849, legacy 24+4, blind 39/40, holdout 38/40 · base/results.txt và eval-*.log. 3.0.1-B/C IN_PROGRESS · 6 ghi chú Image-Line, POST /coach-input, bỏ B khi đóng, định tuyến chủ đề. pytest tests/test_{teacher,mix_coach,coaching,knowledge}.py 79 pass g2.txt. Edge --workers=1 path-pc teacher-pc 8 pass green/edge.log trước bổ sung kiểm tra bỏ B. Đã xem ảnh road33{red2,green}1366.png. Chưa đủ stress đa tab. Tiếp theo · Chạy suite trên snapshot, kiểm tra hồi quy, audit và validate riêng ở 3.1.

- 455f504 + diff · 3.0.1-C FAIL sau khi sinh OpenAPI · v301/typecheck.log trùng tên Question, build bị ngắt. Đổi thành CoachQuestion và tạo lại models.ts, npm.cmd --prefix frontend run typecheck PASS. Tiếp theo · Chạy lại toàn bộ trong v301b.

- 8f2a8f9 + diff · 3.0.1 8f2a8f9 PASS suite v301b · Python 912, FE 13, Edge 58, legacy 24+4, holdout 39/40 thiếu automate gain. 3.1-A/B IN_PROGRESS · collect/collection.json, run31/audit.json validate.json 113 ghi chú / 109 URL / 51 bài mới, test_partial_build lỗi token hóa hai lần đã sửa, 86 pass pilot2.txt. coach/review.py và tools hỗ trợ phân quyền, kiểm tra, chống ghi đè, adapter CPU chưa có model embedding và quyền. Xem KNOWLEDGE.md. Tiếp theo · Chạy v31, bổ sung bằng chứng Coach 3.2 và nộp bài 3.3. Còn thiếu 500 mục và đánh giá khóa.

- a6a9fe1 + diff · 3.2-A/B IN_PROGRESS · tests/test_dialogue.py 2 lỗi trước sửa, 76 qua cùng tests/test_coaching.py tests/test_teacher.py, dialogue.txt. CoachMemory, CoachPlayer, api/teaching.py, model chỉ sinh câu hỏi mở đã kiểm tra. Blind CPU model32 0/40 rồi model32b 18/40 được nhận, 22 dự phòng, trung vị 1318 ms p95 1986 ms, 40 nguồn, chưa đánh giá bởi người nghe. Edge e32/edge.log 7 ca qua, đã xem ảnh e321366. 3.1 v31 Python 916 pass. Tiếp theo · Kiểm tra v31 và v32. Làm MIDI, stem và bố cục 3.3 từ tests/test_studio_review.py đang đỏ. Còn đánh giá độc lập và hoàn thiện bộ nhớ.

- 184f612 + diff · 3.1 a6a9fe1 v31 Edge 57 pass 1 fail khi mở thư viện 1440, retry31 3/3. 4 bộ cũ 40/40 nguồn mỗi bộ. 3.2 184f612 v32 Python 922 pass, Edge analyzer lỗi selector chọn file JSON. 3.3 IN_PROGRESS · api/review.py, coach/studio_review.py, StudioReview.tsx, sửa mở bộ nhớ. grid3 8 lỗi do zip, grid4 56 qua. e33/edge.log 10 qua gồm analyzer, playback, MIDI, stem và hook. Đã xem ảnh e33stem. Chưa có mẫu đích để nhận nốt thiếu, chưa đánh giá người thật. Tiếp theo · Chạy suite v33, tiếp tục bộ đánh giá, gói nghe và đo tình trạng thực tế.

- 938eb65 + diff · 3.3 938eb65 suite v33 Python 967 pass, lint, typecheck, build, FE unit OK. 3.2 v32 Edge 58 pass / 1 lỗi analyzer đã chạy lại e33. Mục 8 IN_PROGRESS · tools.teacher_eval development ban đầu Hit@1 58/60, ngoài phạm vi 19, làm rõ 6. Sau cập nhật ý định và bộ lọc, eval2 60/60, 20, 20. 2 tập nội bộ khóa SHA256 ở tests/coach_pc, không trùng câu sau fold hay cặp nguồn và mục, trùng 1 chủ đề. Chưa chấm sư phạm. Tiếp theo · Đóng băng, chạy locked riêng, không chỉnh theo lỗi đã xem. Hoàn thiện gói nghe và kiểm tra CLI.

- 2455a5a + diff · Mục 8 FAIL tại 2455a5a · locked 24/60 Hit@1, 27/60 Hit@3, MRR 0,4283, ngoài phạm vi 17. Đã chuyển thành hồi quy, sửa cụm nhạc lý trong coach/knowledge.py, regression4 56/60, 57/60, MRR 0,9417. Khóa lại fresh.json trước lượt mới. v33 938eb65 Edge 60/60, 4 bộ cũ mỗi bộ 40 nguồn 10 từ chối 10 thiếu đều qua. Tiếp theo · Chạy fresh một lần trên snapshot đã khóa, lưu báo cáo, tạo gói thử nghe và kiểm tra luồng thật.

- 3ee74dd + diff · 3.2/3.3 IN_PROGRESS 3ee74dd · fresh FAIL Hit@1 42/60 Hit@3 44 MRR 0,725. Không chỉnh theo lỗi fresh. tools.coach_turns 16/20 trước sửa, chat2 20/20 mỗi chế độ offline, lỗi giả lập, local 39 lượt có model. tools.listening_pack 12 cặp, 2 phiếu trắng NOT_RUN. sessions/edge.log 3 buổi tự động qua. Thêm nộp hai MIDI và giọng đơn với MIDI. redref 7 fail, greenref 7 pass, alltarget 141 qua. refedge/edge.log 1 qua gồm giọng 440 Hz và 2 MIDI, chưa có giọng hát người. Tiếp theo · Chạy full snapshot cuối, chụp PC, ghi kết quả và kiểm tra preview. Còn dữ liệu, đánh giá độc lập, chỉ tiêu retrieval.

- 7cc0d64 + diff · 3.0.1–3.3 · 7cc0d64 PASS suite kỹ thuật integrated/results.txt 974 Python, 13 FE unit, 63 Edge, legacy 24+4, bộ cũ 4 × 60, lint typecheck build, khớp mã sinh. coach-storage-pc riêng 1/1 kiểm tra 2 tab, JSON và mất mạng. Preview 8766 Edge 159, Patterns menu, 0 request ngoài. Xem docs/coach-roadmap/EVALUATION.md. FAIL nghiệm thu truy xuất 42/60 nguồn đầu, chưa đủ dữ liệu, đánh giá nghe NOT_RUN. Tiếp theo · Tách bộ đánh giá độc lập tiếp theo trước khi sửa theo fresh. Tiếp tục dữ liệu đã kiểm chứng và phần còn thiếu liệt kê trong STATUS.md.

- 2553db1 + diff · P0 · HEAD và upstream cục bộ 2553db1, diff rỗng trước sửa. baseline/ 974 Python qua, 13 FE, legacy 24/24 + 4/4, 113 mục trên 109 URL, 51 bài, 0 embedding. Fresh Hit@1 42/60 Hit@3 44/60 MRR 0,725. 3.3.1 FAIL trước sửa · tests/test_scope35.py và test_music35.py 31 lỗi 25 qua. Edge isolation-pc tái hiện mất MIDI khi đổi thể loại và giữ kết quả khi đổi hồ sơ. Suite · .local-grading/road35/. Tiếp theo · Sửa parser, MIDI, genre và scope React. Chạy lại red và kiểm tra kết quả baseline Edge basepc/edge.log.

- 2553db1 + diff · 3.3.1 · 31 lỗi Python và 5 lỗi Edge trước sửa. Đã xử lý cách ly A/B, MIDI, đổi genre, hủy request và quên phiên đa tab, cùng tick, mốc giây/ô nhịp, goal và nhãn thử nghiệm. Khắc phục hồi quy Electropop và 6 ca đơn vị. units 1039 passed (2 warnings), v331 Vitest 13, pc331 Edge 69/69 gồm console, zoom và network payload (snapshot trước sửa đơn vị), xem ảnh road33/road35green1366.png. Fresh vẫn 42/60, 44/60, .725. Lệnh chạy từ root, dùng pytest -q tests và npm.cmd --prefix frontend run test:e2e:pc -- --workers=1. Suite · .local-grading/road35/. Tiếp theo · 3.4 · collector metadata 47/50 locator, rà soát bài tập tự soạn, giữ nguyên quyền bản 3.3. Tiếp tục P2–10.

- f1c9b81 + diff · 3.4 P2 · 50 URL Image-Line qua collector, 47 có locator, duyệt 40 bài tự biên soạn từ 40 trang. coach/studio_exercises.json, collect, references, knowledge, review, API và test. Tổng 153/149 URL, 91 bài có exercise, 40 được nhúng riêng câu hỏi và cách luyện gốc, 113 bản cũ vẫn bị chặn. data35 15 tests, fresh 42/44 trên 60, legacy 24+4. Chưa đủ 500 bài. Đóng băng tools/eval_studio35.tsv (20 dev, 20 held khác chủ đề, chỉ cho 40 bài mới, digest da97732b3c77c961a13ada238e84817ff69392e4b8de4ead9e73893feadb1e17). Suite · .local-grading/road35/. Tiếp theo · P3 · Kiểm thử MiniLM đa ngôn ngữ CPU cục bộ, bốn chế độ. Không thay FTS mặc định.

- 8f74d9a + diff · P3 · coach/hybrid.py, tools/compare_studio.py, api/coaching.py, tests/test_hybrid35.py. 13 tests đạt. bench/dev.json và held.json. Held n=20, Hit@1 FTS/dense/RRF/rerank 14/9/15/17, rerank Hit@3 17 MRR .85 FAIL. FTS mặc định. Qwen embed 501, dùng MiniLM CPU. Thử nghiệm rerank ở API chỉ sắp nguồn được FTS xác nhận. Suite · .local-grading/road35/. Tiếp theo · P4 · phân tích và kiểm chứng lập luận local. P5–10, thêm nguồn đã duyệt và mở rộng đánh giá.

- 8f74d9a + diff · P4 IN_PROGRESS · api/lesson_plan.py, coaching, teaching, tests/test_lessons35.py. 41 passed. Qwen2.5:0.5b CPU qua Ollama chọn nguồn, cách giải thích và bài luyện cho các bài mới (1–2 nguồn), 3 lượt thật 7.75/3.17/3.30s. Từ chối mã ngoài bằng chứng. Chưa có đánh giá sư phạm độc lập, đường cũ vẫn sinh câu gợi mở. Suite · .local-grading/road35/. Tiếp theo · P5–6 · duy trì ngữ cảnh, cá nhân hóa và ôn bài. P7–10.

- 58409af + diff · P5 · api/teaching.py, api/coaching.py, tests/test_dialog35.py. 55 passed. Câu rút gọn dùng lại nguồn hoặc đo lại đúng mốc. Không dùng số đo cũ. Một câu độc lập bị hiểu nhầm là hỏi tiếp (primary 41/60), đã giới hạn tham chiếu vì sao, cần kiểm tra lại. Suite · .local-grading/road35/. Tiếp theo · P6 · hồ sơ và bài ôn, P7 đo MIDI, P8 workspace PC, P9–10 chạy hồi quy.

- 58409af + diff · P6 · CoachMemory/MixCoach. Hồ sơ v2 đọc v1, tùy chọn mục tiêu và DAW, lịch tự đánh giá 32 lượt, lịch sử 12 câu trong RAM. memory Edge 6/6. dialog2 55 passed, fresh primary khôi phục 42/60. Chưa ghép sổ bài nộp thực và lịch học toàn ứng dụng. Suite · .local-grading/road35/. Tiếp theo · P7 bổ sung phân tích MIDI và kiểm tra UI.

- 58409af + diff · P7 · studio_review.py, api/review.py, test_music35.py. 117 passed, xác minh xu hướng lệch với MIDI tự tính, hợp âm đảo, bảy, chín và trường hợp có nhiều tên. Chưa suy diễn hòa âm chức năng hay bè từ stereo. Suite · .local-grading/road35/. Tiếp theo · P8–10 · workspace, kiểm tra màn hình và hồi quy. Tiếp tục bộ đánh giá độc lập và các thiếu hụt P2–7.

- 58409af + diff · P8 · Analyzer, CoachPlayer, MixCoach, StudioReview và mix.css. Kéo thả, lịch sử, tập trung, tốc độ và nghe nốt trên một lane. workspace 2/2, ảnh lộ lớp phủ aside. Đã sửa và thêm kiểm tra elementFromPoint. Preview 8767 HTTP 200, Edge ở 1366, 1440, 1536, 1920, nội dung không tràn. 911×512 tương đương 150% của 1366 cần cuộn. Qwen trả bài hai nguồn trong trình duyệt. Suite · .local-grading/road35/. Tiếp theo · P9 · bộ mới ngoài phạm vi và thiếu dữ liệu. Xử lý BS.1770 bị hiểu nhầm thành thời gian. Giữ fresh ở vai trò development.

- 58409af + diff · P9 IN_PROGRESS · 1070 Python passed, 2 warnings. Bốn bộ offline 60/60 sau khi sửa BS.1770. Bộ scope35 từ 28/30 và 27/30 lên 30/30 mỗi nhóm. Fresh dùng để phát triển 58/60 Hit@1 và Hit@3, MRR .9667. 300 câu mới theo 100 nguồn độc nhất, 150 dev, 150 held. pc35 67 qua, hai lỗi khởi động khi sửa mã, một lỗi ECONNRESET. retry35 11/11. stable35 đang chạy. Suite · .local-grading/road35/. Tiếp theo · Đánh giá 300 câu, tiếp tục hội thoại, dữ liệu, phân tích và P10. Không đổi mặc định, không coi fresh là nghiệm thu.

- 9ccf2f3 + diff · P9–10 · 9ccf2f3 + diff. Bộ frozen35 146/150 trên dev, held 106/150 Hit@1, 118/150 Hit@3, MRR .7444 và 105/150 nguồn đầu thực tế FAIL. Không tối ưu trên nhãn held. C50 50/50 kiểm tra nguồn và chuyển lượt, chưa kiểm định chất lượng giảng. Đã sửa so velocity sau 30 FAIL, 60 ca gồm 30 tổ hợp, 12 pitch, 8 gain, 6 stem, 4 swing. verified/python.log 1130 passed, 2 warnings. finalui build, lint, unit 13/13, Edge 10/11 (today vượt 30s khi chạy song song). stable35 69/70 (workspace test mới chạy trên dist cũ). finalPreview 8767 HTTP 200, Edge 6 khung đều bấm được ô hỏi, Qwen trả lời có hai nguồn. Suite · .local-grading/road35/. Tiếp theo · Chờ clean35/edge.log cho lượt 70 ca trên mã cuối và gate35/results.txt cho bốn bộ cũ. Đọc BUGS, ARCHITECTURE, DATA-COVERAGE, MODEL-BENCHMARK, EVALUATION. Hoàn tất QA-REPORT. Vẫn còn P2 bổ sung nguồn, P3 đạt chuẩn bộ mới, P4–7 và thẩm định sư phạm. Giữ nguyên main.

- 205223b + diff · P2/P9/P10 · thêm 19 bài Ableton từ 19 URL xác minh, collector, exercise, references, check_retrieval35 và test_sources35. 172 bản ghi, 168 URL, 110 bài có cấu trúc, 59 bài nhúng, 3 NXB cho bài có cấu trúc. 1141 Python, 13 unit, Edge 70/70. Held vẫn FAIL 106/150 Hit@1. 139 mã hợp lệ, 34 dẫn nguồn khác, 11 thiếu. Xem QA-REPORT. Suite · .local-grading/road35/. Tiếp theo · Tiếp tục P3 theo thuật ngữ song ngữ và tính đặc hiệu của nguồn. Không dựa vào nhãn held để chỉnh, đánh giá lại trên tập nguyên trạng. P2 còn ít nhất 390 bài, 12 NXB. Kiểm tra 8767, trạng thái git và tránh thay đổi hồ sơ người dùng.

- 1023b11 + diff · P3/P4 · thêm music_terms.py và chỉ mục mục lục song ngữ. refine35 held 119/150, 131/150, MRR .8311 FAIL. Cả 50 hội thoại và 240 câu cũ đạt. Hủy Ollama theo socket riêng, cancel35b 656ms và lượt mới trả hai nguồn. Bản sửa khởi động tự cập nhật và tôn trọng ghim rollback. bilingualgate 1155 passed, 2 warnings. Lượt trước khi đang thay đổi chữ ký LocalPlanner 1 lỗi, đã chạy lại toàn bộ. Suite · .local-grading/road35/. Tiếp theo · P2 · nâng cấp ghi chú cũ thành bài luyện có điều kiện và phép tự kiểm, giữ nguyên quyền cũ. Vẫn thiếu dữ liệu và điểm held. Chạy lại đánh giá và ứng dụng.

- 9ac2938 + diff · P2 · cardsRed 6 ca chưa qua, cardsGreen 23/23. Nâng cấp 49 ghi chú thành bài luyện có câu hỏi, điều kiện, tự kiểm, lỗi và ngoại lệ. Giữ 172 bản ghi, 168 URL, 59 bài được nhúng, 159 bài có 5 trường thực hành, 8 đơn vị xuất bản theo metadata. cardsEval held vẫn FAIL 119/150, 131/150, .8311, 50 hội thoại qua, bốn bộ cũ qua. Edge cardPreview 6 khung PC, ảnh answer.png xác nhận dẫn nguồn MDN. Suite · .local-grading/road35/. Tiếp theo · theoryRed 4/11 FAIL. 51 mục lý thuyết chưa có hai mức giải thích. Sửa các nút hỏi vì sao và ôn ngày mai, kiểm tra lại với Edge và Python. Không thêm quyền.

- 9ac2938 + diff · P2/P5 · 159 bài có hai mức giải thích, 51 ví dụ tự luyện lý thuyết mới. teachPy 1169 qua 2 cảnh báo, teachPC qua 16/16, teachUI qua 13, build, lint. teachEval 119/150 Hit@1, 131/150 Hit@3, .8311 MRR FAIL. Chưa đánh giá bởi giáo viên. Xem QA-REPORT, DATA-COVERAGE và TEACHER. Suite · .local-grading/road35/. Tiếp theo · sectionRed 4 lỗi gồm tham chiếu nhầm mục khi hai mục chung ID, fftSize và đáp ứng xung. Test mới tests/test_recall_sections35.py nằm ngoài commit này, tiếp tục sửa P3/P5 và kiểm tra lại.

- b1795ea + diff · P3/P5 · 37 mục còn thiếu trong từ điển, sửa Simpler chuyển sang Operator, khóa cũ mơ hồ phải hỏi lại. sectionRed 4 lỗi, sectionGreen 39/39. sectionPy 1184 qua 2 cảnh báo. sectionPC 8/8, sectionPreview 6 khung Edge, Simpler qua hai lượt. sectionEval held vẫn FAIL. Giữ mặc định FTS5. Suite · .local-grading/road35/. Tiếp theo · P2 · kiểm tra các nguồn còn lại, khắc phục rủi ro kiểm tra hai locator trong một URL khi tiếp tục thu thập. Xem DATA-COVERAGE và bảng mới đầu STATUS. Chưa phát hành, chưa đổi main. 8767 dùng DB tách biệt.
