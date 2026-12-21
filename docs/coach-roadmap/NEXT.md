# Tiếp tục Coach PC

## Trạng thái 3.5

Nhánh feature/daw-learning-3-3-teacher-pc. Mốc mã đã kiểm thử fdaddce, sau e80130a. Kiểm tra git diff, git status, git log và cuối STATUS.md. Các log nằm tại .local-grading/road35/. Chạy bằng .venv/Scripts/python và npm.cmd --prefix frontend, tách DAW_LIBRARY, DAW_KB và PC_STAGE. Giữ nguyên hai prompt gốc, bộ nghiệm thu và dữ liệu người học.

P2 · 241/500 theo phân bổ, còn thiếu 259. Ưu tiên nhịp và mixing, kiểm tra nguồn và quyền. P3 · 127/150, 138/150, MRR 0,8811. Cần Hit@1 ≥ 85% và MRR ≥ 0,90. Không dùng câu held để sửa. P9 cần giáo viên và người mới đánh giá độc lập. Không phát hành hoặc đẩy nhánh khi chưa được giao. Dùng .venv/Scripts/python -m tools.coverage35 và -m tools.profile_teacher35. Bản xem trước 8782 dùng cơ sở dữ liệu tách biệt trong rhythmServe. Kiểm tra lại cổng trước khi dùng. Chỉ mục 4d0b5521f4cd. Kiểm tra tests/test_rhythm_example35.py, frontend/e2e/rhythm35.spec.ts và tests/teaching_genre35.tsv. Các báo cáo cuối nằm ở rhythmFinal, pulseRelease, rhythmEdge, rhythmEval, rhythmOllama, rhythmMini. Xem DATA-COVERAGE trước khi chọn nguồn mới, kiểm tra cả bài cũ trong grading_sources.tsv để tránh trùng. Phân biệt số bài, số URL và quyền nhúng.
