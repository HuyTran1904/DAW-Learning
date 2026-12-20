# Tiếp tục Coach PC

Nhánh feature/daw-learning-3-3-teacher-pc, mốc trước lát này 7cc0d64. Đọc STATUS.md, git status và git diff. Tệp prompt do người dùng thêm nằm ngoài commit. Dùng .venv/Scripts/python, npm.cmd --prefix frontend, Edge, thiết lập DAW_LIBRARY và DAW_KB mới dưới .local-grading/road33/<run>/ trước kiểm thử theo mục 9. Baseline ở base, lỗi đầu tiên ở red2/edge.log. Checkpoint thu thập ở collect/collection.json. Chỉ dùng ghi chú đã duyệt trong catalog, không nhập tự động.

Tách bộ đánh giá độc lập tiếp theo trước khi sửa theo fresh. Tiếp tục dữ liệu đã kiểm chứng và phần còn thiếu liệt kê trong STATUS.md.

Chưa nghiệm thu đủ 500 mục, bộ đánh giá khóa và hai người nghe. Không phát hành.

## Đường dẫn và ưu tiên

1. Worktree gốc trên Windows, kiểm tra `git status --short --branch`, `git log -5 --oneline`, `git diff`. Mã ứng dụng ở 7cc0d64. Không stage prompt do người dùng thêm. Không dùng DB học thật. Mở [RELEASES](RELEASES.md) để dựng lại preview. Phiên 8766 đã kiểm tra qua Edge ở /studio/analyze, DB thử trong preview/db.sqlite3. Không tắt 8765.
2. Bằng chứng của các mốc nằm trong `.local-grading/road33/`. Xem integrated/results.txt, storage/edge.log, eval2/locked.json, regression4/locked.json, frozen/fresh.json, chat2 và listen. Quay lại [EVALUATION](EVALUATION.md) để chạy lệnh. Chưa đồng nhất đánh giá bằng từ khóa với dạy đúng. Fresh đã đóng băng ở 3ee74dd. Chưa dùng từng câu sai của fresh để tinh chỉnh.
3. Mốc tiếp theo về tri thức là 150 bài đủ điều kiện. Dùng [quy trình quản trị](KNOWLEDGE.md), giữ checksum và quyền. Không nhúng dữ liệu thiếu quyền. Bổ sung thẩm định thủ công, tập mới độc lập trước khi cải thiện truy xuất theo câu sai. Duy trì 24+4 legacy.
4. Cần kiểm tra ngữ nghĩa câu dạy và lời hướng dẫn bằng người thật. Giữ riêng phiếu trắng. Hoàn thiện theo dõi tiến bộ trên nhiều ngày, ABX sau nộp, nhận diện trôi, rubric và giới hạn mục 7. Khi thêm test, chạy toàn bộ PC gồm ca coach-storage-pc mới, hiện có 64 ca. Chưa có xác nhận phát hành.

## Trạng thái 3.5

Nhánh feature/daw-learning-3-3-teacher-pc. Mốc trước lát gần nhất 9ccf2f3. Xem git status, git diff và phần cuối STATUS.md. Hai prompt docs/UPGRADE.md và docs/DAW-Learning-3.0.1-3.3-Codex-AI-Coach-PC.md nằm ngoài commit. Mọi log mới ở .local-grading/road35/. Chạy PowerShell tại root với .venv/Scripts/python và npm.cmd --prefix frontend, đặt DAW_LIBRARY, DAW_KB và PC_STAGE riêng cho từng lượt. Không thay đổi dữ liệu thật.

Chờ clean35/edge.log cho lượt 70 ca trên mã cuối và gate35/results.txt cho bốn bộ cũ. Đọc BUGS, ARCHITECTURE, DATA-COVERAGE, MODEL-BENCHMARK, EVALUATION. Hoàn tất QA-REPORT. Vẫn còn P2 bổ sung nguồn, P3 đạt chuẩn bộ mới, P4–7 và thẩm định sư phạm. Giữ nguyên main.
