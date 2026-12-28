# Mốc gốc 5b5da67384916692f0d6cbbdcee2d10122f50609

28/12/2026, Windows PC, Python 3.11, Node 22, FTS, CPU, thư mục SQLite và KB riêng trong .local-grading/v15, không key trong test. Xác minh SHA-256 bản LF của review140 trùng 80f6686bb91547235fb388b3f6f42dc8741bc79b7417b7ec75075659bd646421.

- before/test.log, pytest -v --tb=short tests/test_review120.py tests/test_review130.py tests/test_review140.py, exit 1, 23,57 s. Bộ cũ 108/108, mới 22/57. Sai ở proposal, keep-force, keep-length, two-drums, unavailable, capture, split, forbid-length mỗi cờ và ba mức PCM_16. Giữ danh sách ID trong log riêng.
- base14/eval.log, python -m tools.eval14 DIR, 300/300 từng cờ. base14/coverage.log, python -m tools.coverage13 --api --output DIR, Top 1 275, Top 3 342 trên 350.
- GET danh mục model qua backend, sandbox chặn mạng, yêu cầu chỉ đọc được phép nhận HTTP 200, có gemini-3.1-flash-lite. Chưa có bằng chứng miễn phí hoặc quyền v15. Không sinh nội dung.
