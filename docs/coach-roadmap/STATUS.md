
# Coach PC 3.0.1 → 3.3

- 5f99858 + diff · P0 IN_PROGRESS · Windows Py 3.11.9 Node 22.22. Baseline git archive 5f99858, .local-grading/road33/base/results.txt, pytest -q 849 pass. 3.0.1 A–C FAIL trước sửa · tests/test_teacher.py 38 fail 25 pass, Edge teacher-pc 1366 giây 1 sai, đóng B vẫn gửi 1024088 thay vì 512044 byte, Pattern 2 trả EQ 2. Tiếp theo · Sửa coach/intent.py, api/mix_coach.py, api/coaching.py, MixCoach.tsx. Chạy lại regression và kiểm tra Edge.

- 5f99858 + diff · 3.0.1-A PASS có giới hạn · coach/intent.py và api/mix_coach.py chọn mốc trước decode. pytest tests/test_teacher.py tests/test_mix_coach.py -k 'not intent' 40 pass 28 deselect, marker.txt. Chưa xác nhận UI. Tiếp theo · Kiểm tra B và nguồn trên Edge, hồi quy toàn bộ.

- 5f99858 + diff · P0 PASS baseline 5f99858 Windows Edge 54/54, FE 13/13, Python 849/849, legacy 24+4, blind 39/40, holdout 38/40 · base/results.txt và eval-*.log. 3.0.1-B/C IN_PROGRESS · 6 ghi chú Image-Line, POST /coach-input, bỏ B khi đóng, định tuyến chủ đề. pytest tests/test_{teacher,mix_coach,coaching,knowledge}.py 79 pass g2.txt. Edge --workers=1 path-pc teacher-pc 8 pass green/edge.log trước bổ sung kiểm tra bỏ B. Đã xem ảnh road33{red2,green}1366.png. Chưa đủ stress đa tab. Tiếp theo · Chạy suite trên snapshot, kiểm tra hồi quy, audit và validate riêng ở 3.1.

- 455f504 + diff · 3.0.1-C FAIL survenu après génération OpenAPI · v301/typecheck.log nom Question dupliqué, build interrompu. Renommé CoachQuestion et régénéré models.ts, npm.cmd --prefix frontend run typecheck PASS. Tiếp theo · Reprendre tous les contrôles dans v301b.

- 8f2a8f9 + diff · 3.0.1 8f2a8f9 PASS suite v301b · Python 912, FE 13, Edge 58, legacy 24+4, holdout 39/40 thiếu automate gain. 3.1-A/B IN_PROGRESS · collect/collection.json, run31/audit.json validate.json 113 ghi chú / 109 URL / 51 bài mới, test_partial_build lỗi token hóa hai lần đã sửa, 86 pass pilot2.txt. coach/review.py và tools hỗ trợ phân quyền, kiểm tra, chống ghi đè, adapter CPU chưa có model embedding và quyền. Xem KNOWLEDGE.md. Tiếp theo · Chạy v31, bổ sung bằng chứng Coach 3.2 và nộp bài 3.3. Còn thiếu 500 mục và đánh giá khóa.

- a6a9fe1 + diff · 3.2-A/B IN_PROGRESS · tests/test_dialogue.py 2 lỗi trước sửa, 76 qua cùng tests/test_coaching.py tests/test_teacher.py, dialogue.txt. CoachMemory, CoachPlayer, api/teaching.py, model chỉ sinh câu hỏi mở đã kiểm tra. Blind CPU model32 0/40 rồi model32b 18/40 được nhận, 22 dự phòng, trung vị 1318 ms p95 1986 ms, 40 nguồn, chưa đánh giá bởi người nghe. Edge e32/edge.log 7 ca qua, đã xem ảnh e321366. 3.1 v31 Python 916 pass. Tiếp theo · Kiểm tra v31 và v32. Làm MIDI, stem và bố cục 3.3 từ tests/test_studio_review.py đang đỏ. Còn đánh giá độc lập và hoàn thiện bộ nhớ.
