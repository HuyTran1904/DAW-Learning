# Tiếp tục Coach PC

## Trạng thái 3.5

Nhánh feature/daw-learning-3-3-teacher-pc. Mốc mã đã kiểm thử d7bad1b, sau 6951b34. Kiểm tra git diff, git status, git log và cuối STATUS.md. Các log nằm tại .local-grading/road35/. Chạy bằng .venv/Scripts/python và npm.cmd --prefix frontend, tách DAW_LIBRARY, DAW_KB và PC_STAGE. Giữ nguyên hai prompt gốc, bộ nghiệm thu và dữ liệu người học.

P2 · 223/500 theo phân bổ, còn thiếu 277. Ưu tiên nhịp và mixing, kiểm tra nguồn và quyền. P3 · 127/150, 138/150, MRR 0,8811. Cần Hit@1 ≥ 85% và MRR ≥ 0,90. Không dùng câu held để sửa. P9 cần giáo viên và người mới đánh giá độc lập. Không phát hành hoặc đẩy nhánh khi chưa được giao. Dùng .venv/Scripts/python -m tools.coverage35 và -m tools.profile_teacher35. Bản xem trước 8778 dùng cơ sở dữ liệu tách biệt trong platformServe. Kiểm tra lại cổng trước khi dùng. Đã sửa hostRed, switchRed, sameRed. Kiểm tra lại bằng tests/test_platform35.py, frontend/e2e/workspace35.spec.ts. Cần tiếp tục kiểm tra khi người học mô tả đổi dự án qua hai DAW, phủ định và tên rút gọn. Chỉ mục hiện tại 2e1f09af73a3.
