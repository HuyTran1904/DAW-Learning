# DAW Learning — Trạng thái & Backlog hiện tại

> Lịch sử các mốc đã hoàn tất (M0–M6, 1.0–15.0.1, PC học qua dự án A–D, 2.337 dòng / 453,6 KB) đã được lưu trữ đầy đủ tại [docs/archive/TASKS_ARCHIVE.md](docs/archive/TASKS_ARCHIVE.md).

## 1. Trạng thái hiện tại (`feature/project-learning-pc` · mốc `8b3d899` · 30/12/2026)

- **PC v16.1–v17 (Đang hoàn thiện & kiểm chéo ngoại tuyến):**
  - **A1–A4 (`api/projects16.py`, `evidence17`):** Tách tham chiếu A/B và C trong bản ghi nối tiếp; kiểm cùng sổ khi đọc/ghi/archive (không migration SQLite); giữ mã thao tác cùng payload khi thử lại.
  - **v17 B1–B3 (`ListeningRoom.tsx`, `BlindRound.tsx`, `Showcase17.tsx`, `share17.ts`):** Phòng nghe cục bộ (A/B/C ẩn tên hai lượt, cân RMS chênh 6,02 dB trong ±0,01 dB), 3 bài thực hành không thanh lưu nổi che số đo, xuất gói giới thiệu cục bộ kiểm CRC & loại chunk JUNK.
  - **Kiểm chéo v17:** Đã sửa thứ tự gắn sự kiện chọn WAV trước focus cho ca timeout U13 ở zoom 125%; chờ chạy lại lượt hồi quy cuối trên bản dựng cuối và chưa có đánh giá nghe trên loa thật / người học thật.
- **Đợt 1 rút gọn cho V2 — Hoàn tất (30/12/2026):**
  - Chốt phạm vi V2 (`frontend/` + `api/`) là sản phẩm chính, đóng băng hoàn toàn V1 Streamlit (`app.py`, `coach/*_ui.py`, `coach/assets/studio.css`), bổ sung quy tắc chống tạo file hậu tố số và chống nhồi CSS cuối `aurora.css` vào [AGENTS.md](AGENTS.md).
  - Lazy-import `pyloudnorm` và `scipy.signal` (kèm PEP 562 `__getattr__` trong `coach/audio.py` và 9 module DSP nạp cùng `api/main.py`): `scipy.signal` & `pyloudnorm` không còn nạp khi `import api.main` (`LOADED_SCIPY_SIGNAL=False`, `LOADED_PYLOUDNORM=False`).
  - Loại bỏ chặn asyncio event loop ở `api/main.py` (`read_midi`, `song_import`), `api/selfstudy.py` (`blind`), `api/lesson11.py` (`augment`), `api/teacher15.py` (`close`, `grant`, `follow`, `send`).
  - Xóa 2 hàm dead code xác minh 100% (`coach/music_request.py:needs_classifier`, `coach/teacher15.py:supported_level`).
  - **Kiểm chứng:** `python -m api.contracts` đạt; `pytest` `32` tệp (nhóm CI lõi + toàn bộ module vừa sửa) đạt **`1.024/1.024`** (`0` lỗi, `206,94 s`). Giới hạn: đo cold-start trên 1 máy Windows cục bộ; chưa chạy toàn bộ `6.081` ca pytest hay Playwright Edge vì không thay đổi frontend/UI.

## 2. Backlog ưu tiên sắp tới

### Ưu tiên 1 — Chốt kiểm chéo v17
- [ ] Chạy lại bộ Playwright Edge mục tiêu (`project16.spec.ts`, `project17.spec.ts`) tại 100% và 125% zoom trên bản dựng cuối để xác nhận hết timeout U13.
- [ ] Chốt commit sạch các tệp v16.1–v17 đang thay đổi trên `feature/project-learning-pc`.

### Ưu tiên 2 — Dọn gọn kỹ thuật V2 theo [docs/AUDIT_REPORT.md](docs/AUDIT_REPORT.md)
- [x] **Đợt 1 rút gọn (V2 Quick Wins):** Đóng băng V1 trong `AGENTS.md`, lazy-import `pyloudnorm`/`scipy.signal`, bọc `run_in_threadpool` / đổi `def` cho các điểm chặn event loop trong `api/`, xóa 2 hàm dead code (`needs_classifier`, `supported_level`), thu gọn `TASKS.md` (< 150 dòng).
- [ ] **Đợt 2 (Giảm phình & Hợp nhất backend V2):**
  - Hợp nhất các chuỗi module đánh số phân mảnh (`coach/teaching11/13/14.py`, `coach/trials12/13/14.py`, `coach/graph11/12.py`, `api/review.py` & `api/review11.py`).
  - Rà soát & xác nhận xóa 2 route ít/chưa dùng (`POST /api/v1/studio/import/project`, `POST /api/v1/review-listen`).
- [ ] **Đợt 3 (Tối ưu sâu & Cắt God Files V2):**
  - Phân tách các God Files & hàm phức tạp nhất (`coach/teacher15.py` 936L, `coach/knowledge.py` 852L / CC=198, `api/coaching.py` 708L / CC=173, `coach/task_concepts.py` 706L, `coach/intent.py` 593L / CC=168, `api/main.py:create_app` 411L).
  - Lazy-import `scipy.io` (`~655 ms` ở `coach/practice_score.py` và các lesson WAV) nếu cần rút ngắn cold-start sâu hơn nữa.
  - Phá 5 cụm circular import giữa `coach/*` và `api/*`; thêm phân trang cho `/api/v1/self/units` (`329,4 KB`), `/api/v1/versions`, `/api/v1/abx`; bổ sung unit test trực tiếp cho `api/teacher15.py` và `api/windows14.py`.

### Ưu tiên 3 — Hợp nhất giao diện & kiểm thử người học thật
- [ ] Quyết định hướng hợp nhất nhánh giao diện `feature/aurora-ui-upgrade` (Atelier) với `feature/project-learning-pc`.
- [ ] Thực hiện phiên đánh giá nghe trên loa thật và người học mới trong FL Studio (theo phiếu trống `docs/PROJECT-TRIAL-PC.md`).
