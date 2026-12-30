# Báo cáo Kiểm toán Kỹ thuật Toàn diện (Deep Technical Audit)

- **Ngày thực hiện:** 2026-12-30
- **Nhánh / Mốc đo:** `feature/project-learning-pc` · commit `8b3d899` (kèm các tệp v16.1–v17 đang làm việc trong working tree)
- **Phạm vi & Nguyên tắc:** Chỉ đọc và đo đạc bằng công cụ tĩnh/động trên Python 3.11.9 (`.venv` không cài sẵn `ruff`/`vulture`/`radon`, toàn bộ phép đo thực hiện bằng script dùng `ast`, `os.scandir`, `time.perf_counter()`, `python -X importtime`, `TestClient`, `pytest` và `vitest`). **Không xóa code, không refactor trong lượt này.**
- **Hạn chế của phép đo:** Quét tĩnh AST và chỉ mục chuỗi không thể phát hiện 100% trường hợp `getattr(mod, dynamic_name)` nếu có; thời gian import và độ trễ API đo trên 1 máy Windows cục bộ (phụ thuộc trạng thái cache đĩa OS); bộ kiểm thử lõi (`432` Python + `273` Vitest) chạy trực tiếp trong lượt này, còn toàn bộ `6.081` ca pytest và Playwright Edge mở rộng lấy làm tham chiếu từ cấu hình CI & nhật ký gần nhất.

---

## 0. Tổng quan Dung lượng Kho mã nguồn (Footprint)

### 0.1. Thống kê theo thư mục cấp 1

| Thư mục / Nhóm | Dung lượng Git Tracked | Số tệp Tracked | Dung lượng Đĩa cục bộ | Ghi chú |
| --- | ---: | ---: | ---: | --- |
| `docs/` | **11,43 MB** | 277 | 11,45 MB | Chiếm **50,8%** toàn bộ repo tracked (chủ yếu ảnh PNG `docs/v10/screenshots/` & báo cáo phiên bản) |
| `coach/` | **5,80 MB** | 556 | 8,55 MB | Lõi DSP, giáo trình `depth91/` (350 JSON = 2,62 MB), `coach_notes.json` (1,17 MB), Streamlit UI |
| `frontend/` | **1,94 MB** | 317 | 179,66 MB | Ứng dụng React/TS/CSS (`node_modules` chiếm phần còn lại trên đĩa) |
| `tests/` | **1,58 MB** | 351 | 9,01 MB | Bộ test Python (`6.081` ca) |
| `tools/` | **0,79 MB** | 153 | 2,02 MB | Script đánh giá, sinh gói, đối chiếu (`*10.py`..`*80.py`) |
| `(root files)` | **0,56 MB** | 19 | — | `TASKS.md` (trước khi thu gọn: 453,6 KB), `app.py`, `release_windows.py`, lockfiles |
| `api/` | **0,41 MB** | 51 | 1,15 MB | Backend FastAPI (`95` route) |
| **Tổng Tracked** | **22,52 MB** | **1.727** | — | — |
| *(Không tracked trên đĩa)* | — | — | `.local-grading` **65,75 GB**, `.ml6` **23,32 GB**, `.ml5` **8,54 GB**, `dist` **1,40 GB**, `.venv` **618,5 MB** | Thư mục cục bộ nặng ~**99,6 GB** ngoài Git |

### 0.2. Top 15 tệp lớn nhất trong Git Tracked

| # | Tệp | Kích thước | Số dòng | Vai trò / Nhận xét |
| ---: | --- | ---: | ---: | --- |
| 1 | `coach/coach_notes.json` | 1.141,6 KB | 24.117 | Kho tri thức sư phạm (422 bản ghi JSON) |
| 2 | `docs/v10/LESSON_AUDIT.tsv` | 643,7 KB | — | Bảng kiểm toán 350 bài học (CI đối chiếu `git diff`) |
| 3 | `docs/v10/screenshots/wave-desk.png` | 596,3 KB | — | Ảnh minh họa v10 lưu trực tiếp trong Git |
| 4 | `docs/v10/screenshots/inversion.png` | 567,2 KB | — | Ảnh minh họa v10 |
| 5 | `docs/v10/screenshots/meter58.png` | 470,7 KB | — | Ảnh minh họa v10 |
| 6 | `TASKS.md` *(trước thu gọn)* | 453,6 KB | 2.337 | Nhật ký mọi phiên từ M0→v17 (**đã chuyển sang `docs/archive/TASKS_ARCHIVE.md`**) |
| 7 | `docs/v10/screenshots/returning.png` | 354,2 KB | — | Ảnh minh họa v10 |
| 8 | `docs/v10/screenshots/today-1366.png` | 351,1 KB | — | Ảnh minh họa v10 |
| 9 | `docs/v10/screenshots/preview.png` | 332,8 KB | — | Ảnh minh họa v10 |
| 10 | `docs/v10/screenshots/progress-1366.png` | 320,5 KB | — | Ảnh minh họa v10 |
| 11 | `docs/v10/screenshots/voice.png` | 302,0 KB | — | Ảnh minh họa v10 |
| 12 | `docs/v10/screenshots/listen.png` | 296,8 KB | — | Ảnh minh họa v10 |
| 13 | `docs/v10/screenshots/audition.png` | 290,4 KB | — | Ảnh minh họa v10 |
| 14 | `docs/v10/screenshots/practice-1366.png` | 270,6 KB | — | Ảnh minh họa v10 |
| 15 | `docs/v10/screenshots/learn-1366.png` | 266,7 KB | — | Ảnh minh họa v10 |

*(Xét riêng tệp mã nguồn theo số dòng lớn nhất: `frontend/src/aurora.css` 5.081L, `coach/studio_exercises.json` 3.444L, `coach/practice_cards.json` 1.453L, `frontend/src/App.tsx` 1.347L, `frontend/src/MixCoach.tsx` 1.346L, `frontend/src/models.ts` 1.263L, `frontend/src/Daily.tsx` 1.255L, `frontend/src/SelfStudy.tsx` 1.088L, `coach/teacher15.py` 936L, `coach/knowledge.py` 852L.)*

---

## 1. Quét Code rác & Trùng lặp (Dead Code & Duplication)

### 1.1. Cấp file/module (`235` module trong `api/` và `coach/`)
- **Module mồ côi hoàn toàn (0 static import & 0 tham chiếu CLI/chuỗi):** **`0` file**. Không có file `.py` nào trong `api/` hoặc `coach/` bị bỏ quên hoàn toàn không liên kết.
- **Dynamic import (`importlib` / `__import__`):** **`0` chỗ** trong toàn bộ `api/`, `coach/`, `tools/`, `tests/`, `app.py`.
- **5 module không có static import từ code production nhưng đang được gọi qua CLI / launcher / test (KHÔNG phải rác):**
  1. `api/contracts.py` (`40L`) — kiểm tra hợp đồng schema với `frontend/src/models.ts` và `tests/test_classroom.py`.
  2. `api/e2e.py` (`93L`) — chạy máy chủ thử cho `frontend/e2e/server.ts` và `tools/live_cancel35.py`.
  3. `api/preview.py` (`60L`) — entrypoint khởi chạy cục bộ từ `start-v2.cmd`, `tools/kit14.py`, `tools/preview40.py`.
  4. `coach/check_install.py` (`58L`) — gọi trực tiếp bởi `install.cmd` và `tests/test_install.py`.
  5. `coach/delivery_cli.py` (`51L`) — CLI đóng gói gọi bởi `coach/delivery_ui.py` và `tests/test_delivery.py`.

### 1.2. Cấp hàm / class / FastAPI route không có nơi gọi
- **Hàm/class xác minh 100% không có bất kỳ nơi gọi nào trên toàn repo (kể cả `tests/` và `tools/`):**
  - `coach/music_request.py:128` — `def needs_classifier` (`3L`, 0 tham chiếu ngoài chính định nghĩa).
  - `coach/teacher15.py:325` — `def supported_level` (`2L`, 0 tham chiếu ngoài chính định nghĩa).
  - *(4 hàm/class khác có xuất hiện trùng tên ở file khác nhưng cần đối chiếu kỹ trước khi chạm: `coach/abx_history.py:163 periods`, `coach/weekly_goals.py:137 validate_records`, `coach/trials13.py:86 Trial13`, `coach/trials14.py:89 Trial14` — `Trial13`/`Trial14` thực chất đang được dùng trong `tools/live12.py`.)*
- **FastAPI Routes (`95` route trong `api/`):**
  - Phần lớn route chưa khớp grep chuỗi đơn giản ở `frontend/src` là do frontend nối prefix động (`request("clap/...")`, `request("self/...")`, `request("projects16/...")`, `request("songs/...")`, `request("teacher15/...")`).
  - **2 route đáng kiểm tra thật sự ít/chưa gọi từ frontend và chưa có test trực tiếp:** `POST /api/v1/review-listen` (`api/main.py:288`, `review_prompt`) và `POST /api/v1/studio/import/project` (`api/main.py:280`, `project_import` chỉ trả lại nguyên `item`).

### 1.3. Phân tích các nhóm module trùng vai trò / đánh số hậu tố (`45` file có hậu tố số trong `api/` + `coach/`)

| Nhóm / Cặp module | Số dòng | Điểm gọi thực tế (Live callers) | Đánh giá vai trò & Trùng lặp |
| --- | ---: | --- | --- |
| `api/review.py` vs `api/review11.py` | 280L / 170L | `api.main` gọi cả hai (`review11` import `review`) | `review.py` chấm bài nộp file; `review11.py` gắn tầng giải thích v11 bọc lên trên — **nên gộp vào package `api/review/`** |
| `coach/review.py` vs `coach/review76.py` | 143L / 64L | `coach.review`: 18 callers; `review76`: `api.studies75`, `tools/*` | Khác vai trò (`review.py`: kho quyền/ngữ liệu ngoại tuyến; `review76.py`: chọn bài nghe theo mã) — **tên gây nhầm lẫn mạnh, cần đổi tên rõ domain** |
| `coach/graph11.py` vs `coach/graph12.py` | 87L / 470L | `graph11`: 2 (`api.lesson11`, `tools.graph11`); `graph12`: 9 callers | Hai thế hệ đồ thị tri thức tồn tại song song (`api.lesson11` import cả hai!) — **nên hợp nhất thành `coach/knowledge_graph.py`** |
| `api/projects.py` vs `api/projects16.py` | 91L / 270L | `api.main` gọi cả hai; `api.backups` gọi `projects16` | `projects.py`: portfolio/syllabus V1; `projects16.py`: sổ dự án v16/v17 — **nên gom chung domain `api/projects/`** |
| `coach/course.py` vs `coach/course13.py` | 61L / 329L | `course`: 6 callers (V1 + `app.py`); `course13`: 7 callers (V2 API) | Khác thế hệ (`course.py` ánh xạ CSV V1; `course13.py` đồ thị cạnh 350 bài V2) — **tên trùng, cần đặt tên rõ (`syllabus_csv.py` vs `course_edges.py`)** |
| `coach/teaching11.py` / `13.py` / `14.py` + `api/teaching.py` | 169 / 113 / 123 / 226L | `api.lesson11`, `api.review11`, `coach.gemini11` gọi chéo cả 3 | **Phân mảnh theo số phiên bản nặng nhất** (v11 → v13 → v14 gọi vòng nhau) — **ưu tiên gộp trong Đợt 2** |
| `coach/trials12.py` / `13.py` / `14.py` | 72 / 94 / 97L | `coach.gemini11`, `coach.budget11`, `tools.live12/14` | 3 file chính sách live-test gần giống hệt khung (`Trial13`/`Trial14` lặp lại cấu trúc của `trials12`) — **rất dễ gộp thành 1 module `coach/trial_policy.py`** |
| `api/teacher15.py` + `coach/teacher15.py` | 342L / 936L | `api.main`, `api.inspect14`, `tools.live15` | Bộ khung sinh lời giảng có kiểm soát mới nhất (`coach/teacher15.py` là God File số 1: 936 dòng) |
| `coach/fl_mix_listening.py` / `fl_rhythm_listening.py` / `fl_vocal_listening.py` | 180 / 189 / 101L | Gọi bởi luồng bài nghe FL (`api/coaching.py`, `coach/mix_examples.py`) | **Không trùng vai trò** — mỗi file tổng hợp tín hiệu WAV mẫu riêng cho Mix / Rhythm / Vocal (độc lập DSP, giữ nguyên; riêng `fl_rhythm_listening.py:score` có độ lồng ghép sâu `nest=29`, `CC=101`) |

### 1.4. Kiểm tra rác CSS/Asset (`coach/assets/studio.css`, `player.css`)
- **`coach/assets/studio.css` (`365` dòng, `26.695` bytes):**
  - Trong 10 class không khớp tĩnh, 9 class thực tế được sinh động qua f-string (`pill-{tone}` ở `coach/ui/components.py`, `budget-{tone}` ở `coach/planner_ui.py`).
  - **1 class xác minh 100% rác (0 tham chiếu toàn repo):** `.graph-scroll-note`.
  - **25 selector bị khai báo trùng lặp / ghi đè nhiều lần** trong cùng một file CSS (nặng nhất: `.stApp` **5 lần**, `[data-testid="stAppViewContainer"]` **4 lần**, `[data-testid="stMetric"]` **4 lần**, `[data-testid="stSidebar"]` **3 lần**, `.studio-card` **3 lần**, `.studio-brand` **3 lần**, `.lesson-steps` **3 lần**, `.hero-eq` **3 lần**), gây khó kiểm soát thứ tự ưu tiên CSS.
- **`coach/assets/player.css` (`17` dòng, `1.333` bytes):** Gọn, 0 class thừa (chỉ `button` xuất hiện 2 lần cho trạng thái thường & media/active).

---

## 2. Quét Độ phình Kiến trúc & Khả năng kiểm soát (Maintainability)

### 2.1. Top 13 God Files (`> 400` dòng trong `api/` và `coach/`)

| # | Tệp | Số dòng | Số hàm top-level | Độ phức tạp nhánh tối đa (Max CC) |
| ---: | --- | ---: | ---: | ---: |
| 1 | `coach/teacher15.py` | **936** | 24 | 68 |
| 2 | `coach/knowledge.py` | **852** | 30 | **198** |
| 3 | `api/coaching.py` | **708** | 11 | **173** |
| 4 | `coach/task_concepts.py` | **706** | 3 | **102** |
| 5 | `coach/intent.py` | **593** | 13 | **168** |
| 6 | `coach/grading_ui.py` | **497** | 13 | 80 |
| 7 | `api/main.py` | **496** | 4 | 2 *(nhưng `create_app` dài 411 dòng chứa ~60 route lồng nhau)* |
| 8 | `coach/chord_search.py` | **483** | 16 | 69 |
| 9 | `coach/graph12.py` | **470** | 18 | 59 |
| 10 | `api/mix_coach.py` | **447** | 4 | 75 |
| 11 | `api/selfstudy.py` | **434** | 7 | **159** |
| 12 | `coach/grading.py` | **421** | 7 | 84 |
| 13 | `coach/music_terms.py` | **413** | 4 | 46 |

### 2.2. Top 15 God Functions (`> 80` dòng hoặc Cyclomatic Complexity cao)

| # | Hàm | Vị trí | Số dòng | Độ phức tạp (CC) | Độ lồng tối đa |
| ---: | --- | --- | ---: | ---: | ---: |
| 1 | `create_app` | `api/main.py:81` | **411** | 2 | 1 |
| 2 | `search` | `coach/knowledge.py:542` | **310** | **198** | 5 |
| 3 | `answer` | `api/coaching.py:372` | **280** | **173** | **14** |
| 4 | `grade` | `coach/grading.py:163` | **257** | 84 | 10 |
| 5 | `attach` | `api/retrieval12.py:132` | **231** | **150** | 5 |
| 6 | `panel` | `coach/grading_ui.py:274` | **222** | 80 | 4 |
| 7 | `parse` | `coach/intent.py:158` | **201** | **168** | 3 |
| 8 | `facets` | `coach/task_concepts.py:523` | **183** | **102** | 5 |
| 9 | `measure` | `api/mix_coach.py:265` | **182** | 75 | 6 |
| 10 | `review` | `api/review.py:117` | **163** | 81 | 3 |
| 11 | `validate` | `coach/grade_cases.py:44` | **148** | **139** | 11 |
| 12 | `augment` (`async`) | `api/lesson11.py:112` | **148** | **109** | 5 |
| 13 | `_render_trial` | `coach/ear_training.py:135` | **146** | 36 | **16** |
| 14 | `validate` | `api/selfstudy.py:185` | **118** | **159** | 5 |
| 15 | `score` | `coach/fl_rhythm_listening.py:56` | **110** | **101** | **29** |

### 2.3. Đồ thị phụ thuộc, Circular Imports & Rò rỉ tầng UI
- **Tách biên `coach/` ↔ `api/` rất sạch:** `0` chỗ `coach/` import ngược `api/`; `0` chỗ `api/` import `*_ui.py` hay `app.py`.
- **Phát hiện 5 cụm Circular Import nội bộ (Tarjan SCC):**
  1. **Cụm NLP/Knowledge (11 module):** `coach.chord_search` ↔ `clauses14` ↔ `editor_choice` ↔ `exercise_match` ↔ `intent` ↔ `interference` ↔ `knowledge` ↔ `music_request` ↔ `music_terms` ↔ `studio_task` ↔ `task_concepts`.
  2. **Cụm Policy/Gemini (9 module):** `coach.budget11` ↔ `gemini11` ↔ `quota15` ↔ `teaching11` ↔ `teaching13` ↔ `teaching14` ↔ `trials12` ↔ `trials13` ↔ `trials14`.
  3. **Cụm API Coaching (6 module):** `api.coaching` ↔ `drums15` ↔ `lesson11` ↔ `retrieval12` ↔ `studio_task` ↔ `windows14`.
  4. **Cụm API Mix/Turn (2 module):** `api.mix_coach` ↔ `api.turn36`.
  5. **Cụm API Review/Studies (2 module):** `api.review11` ↔ `api.studies75`.
- **Rò rỉ nghiệp vụ/I/O/DSP trong các file `*_ui.py`:**
  - `coach/lab_ui.py` (`175L`): gọi trực tiếp **`12` lần** `numpy`/`scipy`/DSP trong file UI (vi phạm nguyên tắc tách DSP khỏi Streamlit trong `AGENTS.md`).
  - `coach/curriculum_ui.py` (`308L`), `coach/grading_review_ui.py` (`265L`), `coach/settings_ui.py` (`237L`), `coach/version_ui.py` (`167L`), `coach/history_ui.py` (`240L`): mở/xử lý `sqlite3`, truy vấn SQL hoặc `json.loads/dumps` trực tiếp trong tầng UI.
  - `coach/studio_ui.py:26`: đọc trực tiếp tệp đĩa `studio.css` trong hàm render.

### 2.4. Kiểm soát `st.session_state` (`app.py` + `coach/`)
- Tổng cộng **`144` khóa chuỗi tĩnh**, **`19` biểu thức khóa động** (f-string / ghép biến) và `2` khóa truy cập kiểu thuộc tính (`st.session_state.export_take`, `st.session_state.export_seen` trong `coach/analyzer_ui.py`).
- **12 khóa dùng chung rải rác nhiều file (không có registry trung tâm):**
  - `page`: ghi ở **8 file** (`abx_ui`, `analyzer_ui`, `mentor_ui`, `overview_ui`, `planner_ui`, `practice_ui`, `session_ui`, `weekly_goals_ui`) và gắn widget `key="page"` tại `studio_ui.py:66`.
  - `selected_skill`: **4 file** (`curriculum_ui`, `planner_ui`, `practice_ui`, `session_ui`).
  - `ear_topic`, `note_saved`, `studio_recent`: mỗi khóa **3 file**.
  - `analysis_current`, `goal-context`, `incoming-question`, `journal-date`, `plan-seven`, `practice_view`, `studio_take`: mỗi khóa **2 file**.
- **Nhận xét chất lượng tên khóa:** Trộn lẫn cả `snake_case` (`selected_skill`, `studio_recent`) và `kebab-case` (`goal-context`, `journal-date`, `plan-seven`), cộng thêm 2 kiểu truy cập hỗn hợp (`st.session_state["..."]` vs `st.session_state.export_take`). Chưa phát hiện khóa chết hoàn toàn (sau khi kiểm chứng `export_take` và `page` có cả đọc và ghi qua thuộc tính/widget), nhưng nguy cơ va chạm khóa khi mở rộng UI rất cao.

---

## 3. Đo Hiệu năng thực tế (Performance & Bottlenecks)

### 3.1. Cold-start & Import Latency (đo bằng `python -X importtime`)

| Điểm vào | Tổng thời gian import | Top thủ phạm kéo chậm (Cumulative ms) | Khuyến nghị |
| --- | ---: | --- | --- |
| **`app.py`** | **3.544,01 ms** (~3,54 s) | `pandas` (**1.519,86 ms**, chiếm 42,9%) · `coach.audio` → `pyloudnorm` → `scipy.signal` (**714,97 ms**, 20,2%) · `streamlit` (**573,42 ms**) · eager-import **24 module `coach/*_ui.py`** ngay ở dòng 8–33 | Lazy-import `pandas` (chỉ nạp khi vẽ bảng/biểu đồ), lazy-import `pyloudnorm`/`scipy.signal` khi thực sự đo âm thanh, và chỉ import trang `*_ui.py` tương ứng với `page` đang chọn! Dự kiến giảm **~2,2 s** cold-start |
| **`api/main.py`** | **2.296,22 ms** (~2,30 s) | `coach.audio` → `pyloudnorm` → `scipy.signal` (**1.059,15 ms**, chiếm 46,1%) · `api.song38` (**493,57 ms**) · `api.review` (**449,14 ms**) · `api.mix_coach` (**382,23 ms**) · `fastapi` (**341,36 ms**) | Lazy-import `pyloudnorm`/`scipy.signal` bên trong hàm đo âm thanh (`coach/audio.py`), giảm ~**1,0 s** thời gian khởi động API & mỗi lượt test worker |

### 3.2. Streamlit Rerun & Caching Audit
- **Tin tốt (đã có `@lru_cache` tốt ở lõi tri thức):**
  - `coach/coach_notes.json` (`1,17 MB`, `422` bản ghi; đọc & parse trung bình **`11,22 ms`** — min `8,46 ms`, max `15,49 ms`) đã được cache qua `@lru_cache(maxsize=1)` theo `(mtime_ns, size)` trong `coach/knowledge.py:314 _catalog()`.
  - `coach/depth91/*.json` (`350` tệp, tổng **`2,62 MB`**; đọc & parse toàn bộ trung bình **`73,70 ms`** — min `41,69 ms`, max `155,56 ms`) đã được cache từng bài qua `@lru_cache` trong `api/depth91.py:96 lesson()` và `coach/graph12.py:130 lessons()`.
- **Điểm nghẽn thiếu cache trên Streamlit rerun:**
  - `coach/studio_ui.py:26 studio_style()` đọc đĩa `coach/assets/studio.css` (`26,7 KB`) trên **mọi lần rerun** (mọi click/nhập liệu) mà không có `@lru_cache` / `@st.cache_data`.
  - `coach/ab_player.py:45 wav_loop_html()` đọc asset và mã hóa lại chuỗi HTML/WAV trên mỗi rerun (không có cache).
  - Chỉ có **1 hàm duy nhất** dùng `@st.cache_data` trên toàn bộ tầng Streamlit UI (`coach/grading_review_ui.py:28 demo_cases`), trong khi `history_ui.py`, `portfolio_ui.py`, `mentor_ui.py`, `version_ui.py`, `lab_ui.py` thực hiện đọc SQLite/JSON/DSP lại trên mỗi rerun.

### 3.3. API Async Blocking & Payload JSON lớn
- **Cơ chế threadpool:** Phần lớn endpoint DSP nặng trong `api/main.py` (`analyze`, `pair`, `stems`, `recover`, `csv_import`, `ask_coach`) và `api/selfstudy.py` (`spectrum`, `levels`, `keys`, `groove`, `wave`) **đã dùng `await run_in_threadpool(...)`** — thiết kế tốt.
- **Các hàm `async def` chặn event loop (KHÔNG dùng `run_in_threadpool`):**
  1. `api/main.py:247 async def read_midi` (`POST /api/v1/midi`) → gọi đồng bộ `midi.decode(...)`.
  2. `api/main.py:276 async def song_import` (`POST /api/v1/studio/import/midi`) → gọi đồng bộ `studio.import_song(...)`.
  3. `api/selfstudy.py:346 async def blind` (`POST /api/v1/self/blind`) → gọi đồng bộ `read_blind(...)`.
  4. `api/lesson11.py:112 async def augment` → gọi truy vấn SQLite & xử lý ngữ cảnh đồng bộ trong hàm `async`.
  5. `api/teacher15.py:203, 222, 239, 328` (`close`, `grant`, `follow`, `send`) → truy cập SQLite ledger (`Budget`) đồng bộ bên trong handler `async def`.
- **Payload JSON lớn không phân trang (đo trực tiếp qua `TestClient`):**
  - `GET /api/v1/self/units`: **`329,4 KB`** (`337.283 bytes`) trả toàn bộ 350 đối tượng `Unit` đầy đủ trong 1 request.
  - `GET /api/v1/self/index`: **`100,8 KB`** (`103.189 bytes`, cold latency `140,1 ms`).
  - `GET /api/v1/versions` và `GET /api/v1/abx`: không có tham số `limit`/`offset`, payload tăng tuyến tính không giới hạn theo lịch sử người dùng.

---

## 4. Kiểm tra Lưới an toàn (Safety Net)

- **Cấu hình CI (`.github/workflows/windows-tests.yml`):** Gồm 4 job Windows (`classroom`, `source`, `browser`, `offline`) kiểm từ `pytest`, `tools.assets10/audit10/listen10/bank10/contrasts10`, `vitest`, `eslint`, `vite build`, Playwright Edge `@pc`, đến đóng gói ZIP ngoại tuyến kiểm SHA-256.
- **Kết quả chạy thực tế trong lượt kiểm toán này:**
  - Tổng số test Python thu thập (`pytest --collect-only`): **`6.081` ca** (thu thập trong `4,91 s`).
  - Nhóm Pytest lõi CI (`10` tệp: `test_classroom`, `test_v2_baseline`, `test_classroom_rewards`, `test_classroom_starter`, `test_classroom_daily`, `test_depth91`, `test_backup10`, `test_selfstudy`, `test_projects16`, `test_evidence17`): **`432 passed, 0 failed` trong `28,71 s`** (`1` deprecation warning từ `starlette.testclient`).
  - Frontend Vitest (`npm run test:unit -- --maxWorkers=2`): **`273 passed, 0 failed` (`33/33` tệp) trong `23,42 s`**.
- **Vùng code lớn (`>= 150L`) chưa có import trực tiếp từ `tests/` (rủi ro cao nếu sửa không cẩn thận):**
  - **Không được chạm tới ngay cả gián tiếp bởi `tests/` (`reach_tests=False`):** `coach/grading_ui.py` (`497L`), `coach/curriculum_ui.py` (`308L`), `coach/ear_training_ui.py` (`266L`), `coach/grading_review_ui.py` (`265L`), `coach/history_ui.py` (`240L`), `coach/mentor_ui.py` (`215L`), `coach/overview_ui.py` (`198L`), `coach/practice_ui.py` (`196L`), `coach/lab_ui.py` (`175L`), `coach/analyzer_ui.py` (`174L`), `coach/version_ui.py` (`167L`), `coach/vocal_comp_ui.py` (`162L`), `coach/groove_review_ui.py` (`155L`).
  - **Chỉ được kiểm gián tiếp (`0` unit test trực tiếp):** `api/teacher15.py` (`342L`), `api/windows14.py` (`176L`), `coach/ear_mixing.py` (`159L`), `api/pitch_lesson.py` (`152L`).

---

## 5. Bảng Phân loại 3 Nhóm & Lộ trình Dọn dẹp 3 Đợt An toàn

### 5.1. Bảng phân loại thành phần

| Nhóm | Đường dẫn / Hạng mục | Lý do ngắn gọn |
| --- | --- | --- |
| **`[Giữ nguyên]`** | `api/contracts.py`, `api/e2e.py`, `api/preview.py`, `coach/check_install.py`, `coach/delivery_cli.py` | Entrypoint CLI/launcher/test hợp lệ (`start-v2.cmd`, `install.cmd`, `e2e/server.ts`) |
| **`[Giữ nguyên]`** | `coach/fl_mix_listening.py`, `coach/fl_rhythm_listening.py`, `coach/fl_vocal_listening.py` | 3 bộ sinh tín hiệu WAV độc lập theo 3 chủ đề khác nhau (Mix / Rhythm / Vocal) |
| **`[Giữ nguyên]`** | `coach/knowledge.py:_catalog()`, `api/depth91.py:lesson()` | Đã có `@lru_cache` chuẩn xác cho `coach_notes.json` và 350 file `depth91/*.json` |
| **`[Gộp dần về sau]`** | `coach/teaching11.py` + `teaching13.py` + `teaching14.py` | Phân mảnh theo số lượt & nằm trong cụm circular import 9 module |
| **`[Gộp dần về sau]`** | `coach/trials12.py` + `trials13.py` + `trials14.py` | 3 file policy gần giống nhau, có thể gom thành `coach/trial_policy.py` |
| **`[Gộp dần về sau]`** | `coach/graph11.py` + `coach/graph12.py` | 2 thế hệ đồ thị cùng bị `api/lesson11.py` import song song |
| **`[Gộp dần về sau]`** | `api/review.py` + `api/review11.py`; `api/projects.py` + `api/projects16.py`; `coach/course.py` + `coach/course13.py` | Cặp V1/V2 đánh số gây nhầm lẫn; gom theo package domain hoặc đổi tên rõ vai trò |
| **`[Gộp dần về sau]`** | `coach/assets/studio.css` (25 selector trùng lặp) | Hợp nhất các block `.stApp`, `[data-testid="stMetric"]`, `.studio-card` bị lặp 3–5 lần |
| **`[Nghi rác - Đề xuất xóa]`** | `coach/music_request.py:128` (`needs_classifier`, 3L) | 0 tham chiếu toàn repo (đã kiểm kể cả `tests/`, `tools/`) |
| **`[Nghi rác - Đề xuất xóa]`** | `coach/teacher15.py:325` (`supported_level`, 2L) | 0 tham chiếu toàn repo |
| **`[Nghi rác - Đề xuất xóa]`** | `.graph-scroll-note` trong `coach/assets/studio.css` | 0 tham chiếu trong `app.py` và `coach/` |
| **`[Nghi rác - Đề xuất xóa]`** | `POST /api/v1/studio/import/project` (`api/main.py:280`) & `POST /api/v1/review-listen` (`api/main.py:288`) | Cần xác nhận: không thấy caller trong `frontend/src` và `tests/`; `project_import` chỉ echo lại input |
| *(Dọn ngoài Git)* | `.local-grading/` (65,75 GB), `.ml5/` (8,54 GB), `.ml6/` (23,32 GB) | Không nằm trong Git nhưng chiếm ~97,6 GB ổ cứng cục bộ — chỉ dọn khi bạn xác nhận các checkpoint ML/grading cũ không còn cần |

### 5.2. Lộ trình xử lý 3 đợt (Chờ bạn chọn đợt thực thi)

1. **Đợt 1 — Quick Wins (Rủi ro thấp, hiệu quả ngay):**
   - *(Đã hoàn tất trong lượt này)* Thu gọn `TASKS.md` (< 150 dòng) và chuyển 2.337 dòng lịch sử vào `docs/archive/TASKS_ARCHIVE.md`.
   - Thêm quy tắc chống đẻ file đánh số (`*17.py`, `turn37.py`) vào `AGENTS.md`.
   - Cache đọc `studio.css` (`studio_style()`), `player.css`/`player.js` (`wav_loop_html()`).
   - Lazy-import `pyloudnorm` / `scipy.signal` trong `coach/audio.py` và lazy-import `pandas` + 24 trang `coach/*_ui.py` theo trang đang chọn trong `app.py` (kỳ vọng giảm cold-start `app.py` từ `3,54 s` xuống `~1,3 s` và `api/main.py` từ `2,30 s` xuống `~1,3 s`).
   - Bọc `run_in_threadpool` cho `read_midi`, `song_import`, `blind` và tách gọi SQLite đồng bộ khỏi các `async def` trong `api/teacher15.py` / `api/lesson11.py`.
   - Xóa các mục dead code đã xác minh 100% (`needs_classifier`, `supported_level`, `.graph-scroll-note`).

2. **Đợt 2 — Giảm phình & Hợp nhất (Kiểm soát trạng thái & giảm phân mảnh):**
   - Tạo 1 module trung tâm quản lý toàn bộ khóa `st.session_state` (`coach/ui_state.py`), chuẩn hóa đặt tên và gom `12` khóa dùng chung nhiều file.
   - Gộp các chuỗi module đánh số trùng vai trò (`trials12/13/14` → `trial_policy.py`, `teaching11/13/14` → `teaching_contract.py`, `graph11/12` → `knowledge_graph.py`).
   - Hợp nhất 25 selector trùng lặp trong `coach/assets/studio.css`.
   - Rút toàn bộ lệnh DSP (`numpy`/`scipy`) khỏi `coach/lab_ui.py` và rút SQLite/JSON trực tiếp khỏi `grading_ui.py`, `curriculum_ui.py`, `grading_review_ui.py`, `settings_ui.py`.

3. **Đợt 3 — Tối ưu sâu (Tách God Files, phá vòng lặp phụ thuộc & mở rộng API):**
   - Tách nhỏ các God Files & hàm CC > 100 theo domain: `coach/teacher15.py` (936L), `coach/knowledge.py` (852L, `search` CC=198), `api/coaching.py` (708L, `answer` CC=173), `coach/intent.py` (593L, `parse` CC=168), `coach/task_concepts.py` (706L), `api/main.py:create_app` (411L → tách thành `APIRouter` theo domain).
   - Phá 5 cụm circular import (đưa kiểu dữ liệu dùng chung xuống module `types`/`contracts` độc lập).
   - Thêm phân trang/tối ưu payload cho `GET /api/v1/self/units` (`329,4 KB`), `GET /api/v1/versions`, `GET /api/v1/abx`; bổ sung unit test cho nhóm `*_ui.py` và `api/teacher15.py` trước khi đại tu UI diện rộng.

