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

- **Đợt 1 nâng cấp UI/UX V2 (Pro-Audio Studio Shell + Daily + MixCoach) — Hoàn tất (30/12/2026):**
  - Tạo [tokens.css](frontend/src/styles/tokens.css) (Pro-Audio Vibrant Dark `#0B0E14`/`#121722`/`#1A2130`, mã màu miền `#F59E0B` Rhythm / `#06B6D4`–`#3B82F6` Harmony / `#A855F7`–`#EC4899` Mix / `#10B981`–`#EF4444` Signal, nhúng cục bộ `@fontsource/jetbrains-mono` + `tabular-nums`, tắt inline font `assetsInlineLimit: 0` trong `vite.config.ts` để đạt 0 lỗi CSP `font-src 'self'`).
  - Tách [StudioShell.tsx](frontend/src/StudioShell.tsx) + [studio-shell.css](frontend/src/styles/studio-shell.css) (`68px` Left Icon Rail 5 mục + dock công cụ nhanh có tooltip, `52px` Top Session/Transport Bar, `30px` Bottom Shortcut Strip).
  - Tách [DailyDrums.tsx](frontend/src/DailyDrums.tsx) + [DailyEqualizer.tsx](frontend/src/DailyEqualizer.tsx) + [practice-lab.css](frontend/src/styles/practice-lab.css) cho `Daily.tsx` (`100vh` locked grid 6 khối đạt 100% viewport ở `1344×756`, `1366×768`, `1440×900`).
  - Tách [CoachEngineBar.tsx](frontend/src/CoachEngineBar.tsx) + nâng cấp [Analyzer.tsx](frontend/src/Analyzer.tsx), [AudioInspector.tsx](frontend/src/AudioInspector.tsx), [MixCoach.tsx](frontend/src/MixCoach.tsx) + [mix-studio.css](frontend/src/styles/mix-studio.css) (giữ cố định 2 cột DAW với Standby Meter Bridge & Spectrum 20Hz–20kHz, lưới drawer 2×2, không nhồi thêm vào `aurora.css`).
  - **Kiểm chứng:** `eslint src` 0 lỗi, `tsc --noEmit && vite build` đạt, `vitest run src` **`274/274`** pass, `python -m api.contracts` đạt, Playwright E2E `@pc` (`visual`, `daily`, `daily-controls`, `mix-coach`, `analyzer`) **`10/10`** pass, đối chiếu ảnh `.tmp-ui-review/before/` vs `.tmp-ui-review/after/` (0 lỗi console) và đã hoàn tất vòng tinh chỉnh. Giới hạn: chưa nâng cấp màn `Today`, `Skill Map` (`/learn`), `SelfStudy` và `Studio` hub (đợt tiếp theo); chưa chạy toàn bộ 110+ spec E2E ngoài nhóm mục tiêu.

- **Đợt 2 nâng cấp UI/UX V2 (Khóa cứng App Shell `100vh` + Thiết kế lại `/today`) — Hoàn tất (30/12/2026):**
  - **App Shell ([StudioShell.tsx](frontend/src/StudioShell.tsx), [studio-shell.css](frontend/src/styles/studio-shell.css), [tokens.css](frontend/src/styles/tokens.css)):** Khóa khung desktop `100vh` 3 hàng (`54px` Top Bar + `.studioScrollViewport` cuộn nội bộ + `34px` Bottom Shortcut Strip) giúp Left Rail giữ cố định 10/10 icon khi cuộn và Bottom Bar không bao giờ đè lên thẻ nội dung; sửa pill `0/65 bài đủ bước` nằm ngang không bị cắt chữ; đổi nút `Mix Coach →` sang tím trầm Pro-Audio; hiển thị đúng bộ phím tắt hoạt động thật trên `/today` (`Space`, `1/2/3`, `M`, `Ctrl+K`).
  - **Màn hình `/today` ([TodayWorkspace.tsx](frontend/src/TodayWorkspace.tsx), [TodayHeroCard.tsx](frontend/src/TodayHeroCard.tsx), [TodayMiniStudio.tsx](frontend/src/TodayMiniStudio.tsx), [TodayAbxConsole.tsx](frontend/src/TodayAbxConsole.tsx), [today-studio.css](frontend/src/styles/today-studio.css)):** Tách tiếp 263 dòng khỏi `App.tsx`; gom cấu hình Hero thành 1 dải pill gọn + popover `Chọn lộ trình / Đổi mục tiêu` (6 `<select>`); bổ sung Mini Studio Preview 108.0 BPM 4 lớp nhạc cụ (`Kick/Clap/Bass/Rhodes`) phát Web Audio thật kèm HTML5 `<canvas>` 60fps; kéo `Console ABX` (đồ thị Bell `3.2 kHz` + nghe thử `A/B/X` trực tiếp + đồng hồ/meter 12 vạch) và `Khởi động tai & nhịp` lên trọn vùng nhìn đầu tiên; làm dải `Clap 16 bước` ngang và 3 thẻ Bento đáy đều chiều cao, xóa bỏ 3 dòng link trùng lặp cuối trang.
  - **Kiểm chứng:** `eslint src` 0 lỗi, `tsc --noEmit && vite build` đạt, `vitest run src` **`274/274`** pass, Playwright E2E `@pc` (`home10`, `home-resume10`, `today-pc`, `journey`, `visual`, `daily` `1344/1366/1440`) **`8/8`** pass, kiểm tra trực quan `01-today-top.png` & `01-today-bottom.png` ở `1440×900` (`0` lỗi console).
  - **Micro-polish `/today` (6 điểm):** Sửa phụ đề chuẩn cho thẻ `Phân biệt EQ` (`Nghe A và B rồi tìm bản giống X.`); bỏ chữ lặp `· Chưa cài` trên pill `Làm beat`; gom nhãn phút tuần về cụm trái nhường góc phải thoáng cho `Ghi thêm 15 phút`; tăng độ nét vòng chia 21 vạch núm xoay + đồng hồ `TÍN HIỆU` 22px; căn thẳng dải `Clap 16 bước` thành 1 hàng ngang 3 cụm (`68px`); gắn dữ liệu thật 100% (`LUFS`, `PEAK`, `OFFSET`, `Phase correlation` từ API/state, hiển thị `—` / `Chưa đo` khi chưa lưu bản đo).
  - **Kiểm chứng:** `eslint src` 0 lỗi, `tsc --noEmit && vite build` đạt, `vitest run src` **`274/274`** pass, Playwright E2E `@pc` (`home10`, `home-resume10`, `today-pc`, `journey`, `visual`, `daily` `1344/1366/1440`) **`8/8`** pass, kiểm tra trực quan `01-today-polished.png` & `01-today-bottom.png` ở `1440×900` (`0` lỗi console).

- **Đợt 3 nâng cấp UI/UX V2 (Màn hình `/learn` · DAW Patch Bay 65 kỹ năng + Lưới 3 cột + Hiệu ứng xúc giác 60fps) — Hoàn tất (31/12/2026):**
  - **Kiến trúc & Tách module ([Journey.tsx](frontend/src/Journey.tsx), [learnDomain.ts](frontend/src/learnDomain.ts), [LearnControlBar.tsx](frontend/src/LearnControlBar.tsx), [LearnPatchBay.tsx](frontend/src/LearnPatchBay.tsx), [LearnTierGrid.tsx](frontend/src/LearnTierGrid.tsx), [LearnInspectorDock.tsx](frontend/src/LearnInspectorDock.tsx), [learn-studio.css](frontend/src/styles/learn-studio.css)):** Xóa Hero `StudyHome` trùng lặp khỏi `/learn`, thay bằng Thanh điều khiển Hành trình gọn (`~52px`) gồm `▶ Tiếp tục · <bài>`, badge `● Cần ôn · N` (`pulse-led`), ô tìm kiếm không dấu (`/`), Segmented Control con trượt `[ Bản đồ 65 kỹ năng | Danh sách theo tầng ]` (`1/2`), modal nhanh `Mục lục 350 bài` (Depth91 4 miền) và menu thả xuống `Bổ trợ ▾` (6 công cụ).
  - **Khóa khung `100vh` Split Workspace & Tín hiệu Patch Bay 60fps:** Vùng chính chuyển mượt giữa Bản đồ 65 kỹ năng (thẻ module `198×96px` có vạch màu miền 3px, tiêu đề 2 dòng không cắt `...`, dây Bezier SVG mờ `0.12` tự động phát sáng nhánh tiên quyết vào màu Cyan + nhánh mở khóa ra màu Vàng Champagne kèm xung `cable-flow` `stroke-dashoffset` và làm dịu thẻ ngoài nhánh xuống `0.38`) và Danh sách theo tầng (CSS Grid 3 cột stagger nhanh `15ms`, trần `150ms`); cột phải cố định `LearnInspectorDock` (`332px`) có nút `▶ Nghe thử minh họa` giải mã Web Audio cục bộ kèm 4 cột mini equalizer, chip bài tiên quyết nhảy nhanh, thanh tiến độ 3 bước mượt `260ms`, nút Champagne `Mở bài học →` (hiệu ứng `sheen` + nhấn `40ms scale(0.97)`) và hàng đợi `Cần ôn hôm nay`; hỗ trợ `@media (prefers-reduced-motion: reduce)` và phím tắt ngữ cảnh trên Bottom Bar (`1/2`, `↑↓←→`, `/`, `Enter`, `Ctrl+K`).
  - **Micro-polish `/learn` (4 điểm):** Di chuyển dải lối tắt `StudyHome compact` (`Theo sổ và lịch ôn`, `Mở bài · Z01.01`, `Nền tảng`, `Tự luyện`, `Bản 16 ô`) vào trong dropdown `Bổ trợ ▾` để giải phóng ~44px và bỏ nút vàng tranh spotlight; hạ dây SVG nền xuống `opacity: 0.06`, `stroke-width: 1px` và giữ nền thẻ đặc tuyệt đối (`opacity: 1`, chỉ làm dịu nội dung con `0.42`) để dây không bao giờ cắt lộ qua chữ; nén gọn khoảng cách dọc cụm lọc ở `Danh sách theo tầng`; tăng `padding-bottom: 18px` cho Left Rail để nhãn `Hôm nay` dưới badge `0P` thoáng đáy.
  - **Kiểm chứng:** `eslint src` `0` lỗi, `tsc --noEmit && vite build` đạt (`0` lỗi), `vitest run src` đạt toàn bộ, Playwright E2E `journey.spec.ts` (`1366` & `390`) **`2/2`** pass, kiểm tra ảnh `1440×900` tại `.tmp-ui-review/after/02-learn-{map,list,dropdown}.png` (`0` lỗi console, `scrollWidth=1440`, `scrollHeight=900`). Giới hạn: đánh giá cảm nhận chuyển động thực tế trên màn hình phần cứng 60Hz/120Hz của người học thật chưa chạy.

## Nền tảng trên PC · v18.1–19.4 · 3dfc5a5

Xem [bàn giao, cách mở bài, kiểm thử và giới hạn](docs/FOUNDATION-PC.md). Đã giữ các thay đổi Learn Studio trong thư mục làm việc. Truy cập qua Học tập → Bổ trợ → Nền tảng.

- v18.1 · Kiểm kê 350 bài, 35 học phần, 6 cấp. Xem [CSV](docs/audit/LESSON_AUDIT.csv) và [bản đồ](docs/audit/FOUNDATION_MAP.md). Nền 414 pytest đạt. Đã sửa lỗi cô lập DOM, Learn Studio 3/3 và kiểm lại 369 pytest.
- v18.2 · Bốn ô nhịp, nghe chậm, chọn bản, lưu sổ và các đường bắt đầu theo tình huống. 4/4 ca Edge đạt sau sửa nhãn lưu trùng.
- v18.3 · 6 nhóm ví dụ nghe, hợp âm theo bậc tại F03.02. 369 pytest và luồng Edge từ F03.02 sang nghe nhịp ghép đạt.
- v19.0–19.1 · 6 dạng bài có đề mẫu và đề mới, phản hồi theo lỗi. 3 pytest gồm 42 seed mỗi dạng và 2 ca Edge hợp âm đạt.
- v19.2 · Nhật ký và lịch theo hồ sơ, kỹ năng, bài sửa, hoãn ôn. Đã kiểm 48 giờ và 7 ngày bằng đồng hồ giả. Đề ôn hợp âm cần đổi giọng, ô vận dụng là tự khai.
- v19.3 · Lưới 16 ô, nhập nhịp bốn ô, lưu và nộp lại, đối chiếu WAV, xem phiên bản. 9 pytest và ca Edge đi đúng bài bù F03.09 đạt. Kiểm thêm 2 lượt phát đủ 24 giây và tệp xuất trong Edge.
- v19.4 · 454/454 pytest, 281/281 Vitest, lint, build, hợp đồng API và 51/51 Edge đạt. Đã sửa chuyển nhầm sổ và thứ tự nháp trên Hôm nay. Tái hiện và sửa lỗi hai mã cùng quãng và lịch ôn chọn lại mẫu. Kiểm lại 7/7 ca Edge liên quan. Sau khi bổ sung quãng bốn, năm và âm giai thứ ở F02.04, F02.06 cùng đối chứng ở F03.06, F05.08, kiểm thêm 2/2 ca Edge. [Phiếu cho 5 người mới](docs/FOUNDATION-PILOT.md) để trống. Chưa thử người học, loa thật hoặc FL Studio thật.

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

## PC v17.1–v18 · base 4d429c98271e676567241c97d29d22057d1b6306

- v17.1 A1–A3. Baseline 22 pytest, 9 Vitest, build. Trước sửa V01 ghi nhầm tệp sang hồ sơ khác, V04 mở được đáp án ở mức 0. Đã cô lập phiên đo theo sổ và lượt, tách bản giao khỏi lựa chọn C, lưu tham chiếu gói và kiểm tín hiệu phát. Bảo toàn refPack C cũ. PASS 24 pytest, 10 Vitest, build, 9 ca Edge A sau khi sửa dữ liệu kiểm V02 vốn nhập lại chính chuỗi cũ. Log .local-grading/pc18/{base,red,a-unit,a,a2}.log. Chưa nghe bằng tai. Tiếp theo vòng sửa có Coach.

- v18 B1 · B → C → B ngoại tuyến (PC). PASS build, Edge `project17.spec V08` với FastAPI / SQLite và Python `test_v08_v13_restore_practice_and_append` 1/1. Đã mở ảnh Coach, hai mốc, lưu lý do, nháp riêng, tự kiểm B, lịch và đọc lại bản khôi phục. Còn mở rộng sáu tình huống, trí nhớ và AI tùy chọn.

- v18 B2 · Python `test_project_coach` 8/8, Edge U01/U02/U03/U04/U08/U09/U10/U11/V08 trong 5 ca PASS. Sáu tình huống, thiếu nốt/mốc/project, nghe ẩn tên. Dạng sóng Canvas, mốc đối chứng A/B, kiểm lại lịch sử đang triển khai.

- v18 B3–B5 · `test_project_coach.py` 16/16, gồm lỗi và hết quyền qua MockTransport. Edge zoom 100/125/150/200, clap lưu lại sau mất phản hồi, đổi WAV khi đợi AI và xuất ZIP đúng B/C đã qua. V06 từng lỗi import lúc cập nhật API, chạy lại qua. Đã thu hẹp locator V11 về trạng thái lưu vì Tutor cũng có status. Đang chạy hồi quy. Gemini thật NOT RUN.
