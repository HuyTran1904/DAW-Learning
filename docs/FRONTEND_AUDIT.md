# Frontend Technical & UX Audit (V2 React)

> **Phạm vi kiểm toán:** Chỉ đọc, phân tích tĩnh và chụp ảnh hiện trạng desktop `1440×900` tại `.tmp-ui-review/before/` cho thư mục `frontend/` (nhánh làm việc hiện tại, chưa chỉnh sửa bất kỳ mã nguồn UI nào).
> **Chuẩn đối chiếu:** Hợp đồng Pro-Audio Studio UI/UX & Motion trong [`AGENTS.md`](../AGENTS.md) (`100vh` locked grid, `#0B0D11` / `#13161C` / `#1B1F28` / `#242936`, semantic audio accents `#F59E0B` / `#38BDF8` / `#A78BFA`, 60fps Canvas, cấm `<audio>` thô & `<input type="range">` thô, `JetBrains Mono` + `tabular-nums`, không tường chữ > 3 dòng).

---

## 1. Bản đồ Màn hình, Điều hướng & Trùng lặp (`frontend/src/App.tsx`)

### 1.1. Quy mô mã nguồn `frontend/src/`
- **Tổng số tệp:** `180` tệp trong `frontend/src/`.
- **Top tệp phình lớn nhất (God Files):**
  | Tệp | Số dòng | Kích thước | Vai trò |
  |---|---:|---:|---|
  | `frontend/src/aurora.css` | `5.081` | `108,3 KB` | CSS tổng hợp đè giao diện (`732` `!important`) |
  | `frontend/src/App.tsx` | `1.347` | `51,3 KB` | Shell, router (`30` route), inline `Today`, inline `Progress`, inline `Editor` (clap ~400 dòng) |
  | `frontend/src/MixCoach.tsx` | `1.346` | `58,2 KB` | AI Coach, hỏi đáp, đo tệp A/B, nhận xét, Teacher15, Workshops, StudioReview |
  | `frontend/src/models.ts` | `1.263` | `28,2 KB` | TypeScript contracts khớp `api/contracts.py` |
  | `frontend/src/Daily.tsx` | `1.255` | `43,7 KB` | ABX EQ, Spectrum SVG, 12-Pad Drums, Quests + nhúng trực tiếp `<MixCoach ear />` |
  | `frontend/src/SelfStudy.tsx` | `1.088` | `40,5 KB` | Mục lục 350 bài + trang bài học tự học + sổ lưu trên máy |
  | `frontend/src/Roll.tsx` | `996` | `35,5 KB` | Piano Roll MIDI (hợp âm Đô trưởng & bass) |
  | `frontend/src/mix.css` | `982` | `19,6 KB` | CSS riêng cho `MixCoach` & `Analyzer` |
  | `frontend/src/glow.css` | `833` | `17,5 KB` | Lớp theme cũ tải toàn cục ở `main.tsx` |
  | `frontend/src/console.css` | `737` | `14,3 KB` | Lớp CSS cũ cho `Daily.tsx` |

### 1.2. Kiến trúc Shell & Luồng trạng thái trong `App.tsx`
- **Thanh bên trái (`aside.sidebar`, đo thực tế rộng `206px`):**
  - 5 `NavLink` chính (`Hôm nay /today`, `Học tập /learn`, `Luyện tập /practice`, `Studio /studio`, `Tiến độ /progress`).
  - **5 liên kết phụ `.practiceExtras`** nhồi thêm bên dưới (`Luyện tai /practice/ear`, `Nhịp và groove /practice/clap`, `Piano Roll /practice/triad`, `So sánh ABX /studio/compare`, `Portfolio /studio/portfolio`).
  - Thẻ `DailyTime` (`/progress/calendar`) ở đáy thanh bên.
  - *Sai lệch so với `AGENTS.md`:* Hợp đồng yêu cầu **Icon Rail `64px` tối đa 5 mục cấp 1** (`Today`, `Skill Map`, `Practice Lab`, `Mix Studio`, `Vault`); thanh bên `206px` hiện ngốn thêm `142px` chiều ngang sân khấu âm thanh và nhồi 11 điểm bấm.
- **Thanh trên (`header`, đo thực tế cao `68px`):**
  - Breadcrumb theo route (`<Routes>` lồng bên trong `header`), `liveAudioPill` (chỉ nhận sự kiện `daw-audio-state` từ `audio.ts`), nút mở `CommandPalette` (`Ctrl+K`), chip streak/XP (`scoreline`), và link `/profile`.
  - *Sai lệch so với `AGENTS.md`:* Không phải **Top Transport Bar `52px`** (Play, Loop, BPM, Key, Timecode, Session Progress), và **chưa có Bottom Utility & Shortcut Strip `34px`** (`[Space] Play · [1/2] A/B · [L] Loop`).
- **Quản lý trạng thái toàn cục (`App.tsx:241-278`):**
  - Hàm `reload()` gọi `store.load()` (`/api/v1/home`) chạy lại **mỗi khi đổi `pathname`**, mỗi khi cửa sổ nhận `focus`, và khi đồng hồ qua 00:00 giờ UTC+7. Không có lớp cache theo route hay tách biệt state giữa các màn hình nặng.

### 1.3. Toàn bộ danh mục Route (`30` route + wildcard trong `App.tsx:625-945`)

| Nhóm điều hướng | Route | Component / Render | Ghi chú kiến trúc |
|---|---|---|---|
| **Hôm nay** | `/today` | Inline JSX trong `App.tsx:476-635` (`StudyHome` + `ClapHeroCard` + `Plan` + `recap` + `AtelierLoungeBento` + `homeLinks` + `History latest`) | Ghép 6 khối dọc, `scrollH = 1.333px` |
| **Học tập** | `/learn` | `<Journey />` (nhúng lại nguyên khối `<StudyHome />`!) | `scrollH = 5.622px`, 147 link |
| | `/learn/self/:id?` | Lazy `<SelfStudy />` | Mục lục 350 bài (`4.309px`) & trang bài học |
| | `/learn/song` | `<FirstSong />` | 10 chặng làm bài đầu tiên |
| | `/learn/try`, `/learn/demo`, `/learn/brief` | Lazy `<Project16 kind="beat\|demo\|brief" />` | Thực hành theo dự án v16 |
| | `/learn/check`, `/learn/course`, `/learn/start` | `<Diagnostic />`, `<Course />`, `<FirstSession />` | Khảo sát, lộ trình theo dòng nhạc, buổi đầu |
| | `/learn/:id` | `<Preview />` (`Journey.tsx:207`) | Xem trước 1 trong 65 kỹ năng |
| **Luyện tập** | `/practice` | Inline wrapper + `<Daily />` + 6 link `Bài tập khác` | `scrollH = 1.352px`; `<Daily />` còn nhúng `<MixCoach ear />` |
| | `/practice/clap` | Inline `Editor` (`App.tsx:949-1347`, ~400 dòng!) | Chỉnh nhịp clap — nên tách khỏi `App.tsx` |
| | `/practice/ear` | `<Ear />` (`Practice.tsx`) | Dùng 2 thẻ `<audio>` thô |
| | `/practice/triad`, `/practice/bass` | `<Roll kind="triad\|bass" />` | Piano Roll (`1.054px` bị tràn chiều cao) |
| **Studio** | `/studio` | `<Studio />` | Đổ 8 nút điều hướng + Channel Rack đẩy xuống dưới (`2.340px`) |
| | `/studio/analyze` | `<Analyzer />` → nhúng `<MixCoach />` | Chế độ chưa tải tệp bị sập thành form AI + checkbox Ollama/MiniLM |
| | `/studio/compare` | `<Compare />` | Đối chiếu A/B và ABX tệp cục bộ |
| | `/studio/sound`, `/studio/arrange`, `/studio/fl` | Lazy `<SoundLab />`, `<Arranger />`, `<GuideLab />` | Phòng nghe nhạc cụ, phối từng bè, sơ đồ FL |
| | `/studio/stems`, `/studio/history`, `/studio/portfolio` | `<Stems />`, `<History />`, `<Portfolio />` | Tách stem, lịch sử đo, bàn giao |
| | `/studio/free`, `/studio/paid` | Lazy `<Project16 kind="free\|paid" />` | Sổ hợp tác / việc trả phí |
| **Tiến độ & Khác** | `/progress`, `/progress/calendar`, `/profile` | Inline JSX `App.tsx:695-918`, `<Calendar />`, `<Profile />` | Nhật ký, điểm thưởng, lịch, hồ sơ |
| **Fallback** | `*` | `<Navigate to="/today" replace />` | Chuyển về `/today` |

### 1.4. Các thành phần dùng chung bị phân mảnh
1. **Phân mảnh tới 6 hệ phát âm thanh (Audio Engines) độc lập:**
   - `audio.ts` (`usePlayer` — Web Audio): duy nhất phát sự kiện `daw-audio-state` cho thanh header; các engine khác hoàn toàn "tàng hình" với header.
   - `deck.ts` (`Deck` — Web Audio): dùng riêng cho ABX + EQ + 12-Pad trong `Daily.tsx`.
   - `CoachPlayer.tsx` (`543` dòng): dùng `<input type="range">` cho `MixCoach`, `ClapLab`, `Inspection14`, `ListeningComparison`, `Studies`, `StudioReview`.
   - `SyncedPlayer.tsx` (`515` dòng): dùng 2 `<input type="range">` trong `SoundLab.tsx`.
   - `AudioSession` / `region17.ts`: dùng trong `Project16.tsx` & `ListeningRoom.tsx`.
   - **Thẻ `<audio>` trình duyệt thô (vi phạm trực tiếp `AGENTS.md` mục 5):** xuất hiện ở `6` component TSX (`Analyzer.tsx`, `LessonBody.tsx`, `ListeningRoom.tsx`, `Practice.tsx` ×2, `Starter.tsx`, `StudyMedia.tsx`, cộng thêm `share17.ts` ×2).
   - **Thẻ `<input type="range">` trình duyệt thô (vi phạm `AGENTS.md` mục 5):** `18` thanh kéo trên `11` component (`SoundLab.tsx` ×4, `Daily.tsx` ×3, `ListeningRoom.tsx` ×2, `SyncedPlayer.tsx` ×2, `Arranger.tsx`, `CoachPlayer.tsx`, `KitPicker.tsx`, `ListeningTools.tsx`, `SectionMap.tsx`, `StemActivity.tsx`, `VoiceLab.tsx`).
2. **Modal/Dialog rải rác (`7` nơi dùng `<dialog>` / `showModal`):** `CommandPalette.tsx`, `BlindRound.tsx`, `FirstSong.tsx`, `KitPicker.tsx`, `StudyShelf.tsx`, `UnsavedChangesDialog.tsx`, `Workshops.tsx` — mỗi nơi style và quản lý phím `Escape` riêng.

### 1.5. Dàn trải điều hướng & Trùng lặp chức năng giữa `Daily.tsx`, `SelfStudy.tsx`, `MixCoach.tsx`

| Điểm trùng lặp / dàn trải | Xuất hiện tại | Hậu quả UX & bảo trì |
|---|---|---|
| **Khối `StudyHome` bị dán lặp nguyên xi** | `/today` (`App.tsx:481`) **và** `/learn` (`Journey.tsx:100`) | Chiếm trọn nửa trên màn hình ở cả 2 tab; trên `/learn` đẩy toàn bộ bản đồ 65 kỹ năng tụt khỏi màn hình đầu tiên. |
| **`MixCoach` chạy ở 2 nơi với 2 vỏ khác nhau** | `/studio/analyze` (`Analyzer.tsx`) **và** đáy `/practice` (`Daily.tsx:1242`, prop `ear`) | Người học vừa thấy card `AI Mentor` bên phải trên `/practice`, vừa có thêm nguyên khối `<MixCoach ear />` ẩn dưới đáy trang khiến `/practice` tràn xuống `1.352px`. |
| **Luyện nghe mù A/B & ABX bị tách thành 5 nơi** | `Daily.tsx` (`/practice`), `Compare.tsx` (`/studio/compare`), `MixCoach.tsx` (`ListeningComparison`), `SelfStudy.tsx` (`BlindEvidence`), `ListeningRoom.tsx` (`BlindRound`) | 5 bộ phím tắt, 5 UI switcher A/B/X khác nhau hoàn toàn; người học không biết nên vào đâu để tập nghe A/B. |
| **Cửa vào bài học / chọn bài rải khắp nơi** | `StudyHome` (trên `/today` & `/learn`), `SelfStudy` (`/learn/self` mục lục 350 bài), `Journey` (`65` kỹ năng), `MixCoach` (`StudyShelf` + `Chọn bài tiếp theo từ sổ trên máy`) | 4 danh mục khác nhau nói về cùng 1 lộ trình (`Z01.01`, 65 kỹ năng, 350 bài tự học, 10 chặng bài đầu tiên). |
| **Link farm lặp lại ngay trong nội dung chính** | `/practice` có 6 link `Bài tập khác` cuối trang; `/studio` có 8 nút chuyển trang ở đầu trang; sidebar đã có sẵn `Luyện tai`, `Nhịp và groove`, `Piano Roll`, `So sánh ABX`, `Portfolio` | Gây loạn thị giác và trùng đích đến ở 2–3 chỗ cùng lúc. |

---

## 2. Mổ xẻ `frontend/src/aurora.css` (`5.081` dòng) & Tầng CSS toàn cục

### 2.1. Hiện trạng chồng lấn 23 tệp CSS (`10.485` dòng)
`frontend/src/main.tsx` hiện import nối tiếp **5 tệp CSS toàn cục đè lên nhau**:
1. `style.css` (`626` dòng, `13` biến `:root`) — nền tảng sáng/cũ ban đầu.
2. `night.css` (`190` dòng, `16` biến `:root`) — lớp dark theme đời 1 (xanh navy).
3. `glow.css` (`833` dòng, `19` biến `:root` / `33` lần khai báo) — lớp neon/glass đời 2.
4. `design10.css` (`91` dòng, `21` biến `:root`) — token cho đợt học `10.0`.
5. `aurora.css` (`5.081` dòng, `41` biến `:root`, **`732` `!important`**) — lớp Atelier Obsidian & Champagne Gold đè lên cả 4 lớp trên.

Ngoài ra, **18 tệp CSS khác (`3.664` dòng)** được import trực tiếp từ component (`mix.css` 982 dòng, `console.css` 737, `project16.css` 361, `selfstudy.css` 297, `daily.css` 276, `studyShelf.css` 234, `home10.css` 141, `ear10.css` 117, `stages10.css` 111, `sound10.css` 92, `arrange10.css` 78, `starter.css` 62, `guide10.css` 52, `studies.css` 33, `workshops.css` 29, `inspection14.css` 24, `song.css` 23, `teacher15.css` 15) — nhưng vì đều là CSS thường (không phải CSS Module), chúng rò rỉ toàn cục và gây xung đột trực tiếp với `aurora.css` (dẫn tới các khung xanh navy cũ bị lọt ra trên `/learn/self` và `/learn/self/Z01.01`).

### 2.2. Bản đồ cấu trúc các khối chính trong `aurora.css` (`5.081` dòng)

| Dòng | Số dòng | Số `!important` | Nội dung khối |
|---|---:|---:|---|
| `L1–L82` | `82` | `5` | 2 khối `:root` trùng nhau (`L6–L42` và `L55–L71`) + Global Obsidian Reset |
| `L83–L358` | `276` | `61` | Sidebar (`aside`), Nav pills, Daily timer card, Top header, XP badge |
| `L359–L511` | `153` | `49` | Universal surfaces, typography, buttons, inputs |
| `L512–L1510` | `999` | `32` | Screen 1 (`/today` Hero, Plan card, Bento), `/progress` cards, CommandPalette modal |
| `L1511–L1925` | `415` | `47` | Screen 2 (`/learn` 65-Skill Map & Split Inspector, FirstSong ribbon, A11y helpers) |
| `L1926–L3084` | `1.159` | `228` | Screen 3 (`/practice` ABX Console, Transport, Source cards, EQ Spectrum, Drums, AI Mentor, LED Meter, Quests) |
| `L3085–L3905` | `821` | `140` | Screen 4 (`Roll.tsx` Piano Roll, Keybed, Harmony card, Bottom inspector, Channel Rack) |
| `L3906–L4980` | `1.075` | `166` | Screen 5 (`/studio/analyze` 2-Col Inspector, Logarithmic Spectrum, MixCoach desk, Prompt pill, Evidence box, Blind A/B) |
| `L4981–L5081` | `101` | `4` | `/studio/compare`, Stems, khối `:root` thứ 3 (`L5028–L5037`) cho `10.0` study controls |
| **Tổng** | **`5.081`** | **`732`** | **Chiếm 48,5% tổng lượng CSS toàn frontend** |

### 2.3. Các chỉ số phình & lỗi cấu trúc trong `aurora.css`
- **3 khối `:root` trong cùng 1 tệp (`41` biến duy nhất, `59` khai báo):**
  - **15 biến bị khai báo lặp nguyên xi** chỉ cách nhau 13 dòng (`L6–L42` vs `L55–L71`): `--a`, `--bg`, `--control`, `--edge`, `--ink`, `--lav`, `--light`, `--metal`, `--mint`, `--peach`, `--panel`, `--raised`, `--reward`, `--sidebar`, `--sub`.
  - **12 biến `:root` không còn nơi nào dùng (Dead Tokens):** `--aurora-cyan`, `--aurora-ink`, `--aurora-mint`, `--aurora-peach`, `--aurora-sub`, `--aurora-violet`, `--champagne-deep`, `--hairline-strong`, `--hover-surface`, `--muted`, `--surface-high`, `--void`.
- **`732` lần dùng `!important`** (riêng khối `/practice` 228 lần, `/studio/analyze` 166 lần, `Roll` 140 lần): làm hỏng hoàn toàn cascade tự nhiên, khiến việc bảo trì cực kỳ mong manh.
- **`38` selector bị định nghĩa lặp lại nhiều lần ngay trong `aurora.css`:**
  - `.daily.atelierDailyConsole` (`5` lần!), `.daily section` (`3` lần), `.daily .weekPanel` (`3` lần), `.waveSvgBox svg` (`3` lần), `.atelierInlineScrubber` (`3` lần), `.daily .sources.atelierSourceCards button.sourceHardwareCard` (`3` lần), `.daily .answers button.abxChoiceBtn` (`3` lần), `.daily .eq > svg` (`3` lần), `.daily .pads button:nth-child(n)` (`3` lần), `.daily .coach .atelierEmblem` (`3` lần), `.daily .quests.atelierQuestsCard a` (`3` lần), `#root:has(aside)` (`2` lần), `.bentoCard` (`2` lần)...
- **`9` class chết trong `aurora.css` (không còn xuất hiện ở bất kỳ `*.tsx`/`*.ts` nào):**
  - `.atelierMeasureControls`, `.badgeX`, `.cardX`, `.choiceA`, `.choiceB`, `.loungeSpecs`, `.spectrumHeadIcons`, `.standbyMetricsGrid`, `.standbyTile`.
  - *(Cộng thêm `3` class chết ở CSS cũ: `.cover` trong `style.css`/`night.css`/`glow.css`, `.logTicks` trong `glow.css`/`daily.css`, `.timeScale` trong `glow.css`/`console.css`.)*
- **Typography chưa đạt chuẩn `AGENTS.md`:**
  - **0 kết quả** cho `JetBrains Mono` / `Geist Mono` trên toàn bộ `23` tệp CSS.
  - `font-variant-numeric: tabular-nums` chỉ xuất hiện **`1` lần** trong `aurora.css` (`16` lần trên cả `23` tệp) — các chỉ số BPM, Hz, dB, LUFS, timecode chưa được khóa chiều rộng số.

### 2.4. Phương án tách CSS an toàn (Zero-Breakage Strangler Pattern)
Không xóa nóng `aurora.css` để tránh vỡ các màn hình phụ chưa nâng cấp (như `/studio/arrange`, `/learn/try`, `/progress/calendar`). Chuyển đổi theo kiến trúc 3 tầng rõ ràng:

```text
frontend/src/styles/
  ├── tokens.css            # Nguồn chân lý duy nhất theo AGENTS.md (#0B0D11, #13161C, #1B1F28, #242936,
  │                         # semantic accents #F59E0B / #38BDF8 / #A78BFA / #22C55E / #EAB308 / #EF4444,
  │                         # Be Vietnam Pro + JetBrains Mono + tabular-nums utility)
  ├── shell.module.css      # 100vh Locked Studio Grid (Rail 64px, Transport 52px, Stage, Dock 320px, Strip 34px)
  ├── controls.module.css   # Custom Knob, Fader, ABX Hardware Switch, Peak/LUFS Canvas Meter
  └── legacy-compat.css     # Tạm bọc style.css -> night.css -> glow.css -> design10.css -> aurora.css
                            # trong @layer legacy { ... } để CSS mới (@layer studio) LUÔN thắng mà KHÔNG cần !important!

frontend/src/screens/       # Mỗi màn hình được nâng cấp dùng scoped CSS Module riêng:
  ├── today/Today.module.css
  ├── skillmap/SkillMap.module.css
  ├── practice/PracticeLab.module.css
  ├── mixstudio/MixStudio.module.css
  └── vault/Vault.module.css
```

- **Điểm then chốt:** Bọc các tệp cũ (`style.css`, `night.css`, `glow.css`, `design10.css`, `aurora.css`) vào CSS Cascade Layer `@layer legacy` ngay tại đầu giai đoạn chuyển đổi. Khi đó mọi màn hình cũ vẫn hiển thị nguyên vẹn, còn mọi màn hình mới dùng `tokens.css` + `*.module.css` (thuộc `@layer studio` hoặc unlayered) sẽ **thắng tuyệt đối về độ ưu tiên mà cần `0` `!important`**. Sau mỗi màn hình chuyển xong, xóa dần khối tương ứng khỏi `aurora.css` cho đến khi loại bỏ hoàn toàn tầng legacy.

---

## 3. Hiện trạng Ảnh mốc `1440×900` & Chẩn đoán lỗi UX

Đã khởi chạy V2 cục bộ (`api.e2e`, DB tạm tách biệt) và chụp `8` màn hình chính bằng Playwright (Edge headless `1440×900`, `0` lỗi console) vào `.tmp-ui-review/before/`.

### 3.1. Bảng đo DOM thực tế ở `1440×900`

| Ảnh mốc | Route | `scrollH` (vs `900px`) | Tràn dọc (`100vh`) | `<canvas>` | `<input type="range">` | Số link / nút trong `main` | Số `<p>` |
|---|---|---:|:---:|---:|---:|---:|---:|
| [`01-today.png`](../.tmp-ui-review/before/01-today.png) | `/today` | `1.333px` (`1.5×`) | Có | `0` | `0` | `17` link / `4` nút | `5` |
| [`02-skill-map.png`](../.tmp-ui-review/before/02-skill-map.png) | `/learn` | **`5.622px` (`6.2×`)** | **Nặng** | `0` | `0` | **`147` link** / `7` nút | `69` |
| [`03-selfstudy-index.png`](../.tmp-ui-review/before/03-selfstudy-index.png) | `/learn/self` | **`4.309px` (`4.8×`)** | **Nặng** | `0` | `0` | **`396` link** / `2` nút | **`366`** |
| [`04-selfstudy-lesson.png`](../.tmp-ui-review/before/04-selfstudy-lesson.png) | `/learn/self/Z01.01` | `900px` | Không | `0` | `0` | `2` link / `12` nút | `32` |
| [`05-daily-practice.png`](../.tmp-ui-review/before/05-daily-practice.png) | `/practice` | `1.352px` (`1.5×`) | Có | `0` | **`4`** | `13` link / `29` nút | `2` |
| [`06-mixcoach-analyzer.png`](../.tmp-ui-review/before/06-mixcoach-analyzer.png) | `/studio/analyze` | `900px` | Không | `0` | `0` | `3` link / `15` nút | `3` |
| [`07-piano-roll.png`](../.tmp-ui-review/before/07-piano-roll.png) | `/practice/triad` | `1.054px` (`1.2×`) | Có | `0` | `0` | `2` link / `44` nút | `3` |
| [`08-studio-hub.png`](../.tmp-ui-review/before/08-studio-hub.png) | `/studio` | **`2.340px` (`2.6×`)** | **Nặng** | `0` | `0` | `10` link / `99` nút | `3` |

*(Ghi nhận toàn cục: `asideW = 206px`, `headerH = 68px`, `bodyBg = rgb(7,7,9)`, `bodyFont = "Be Vietnam Pro", Arial, sans-serif`, `canvases = 0` trên cả 8 màn hình.)*

### 3.2. Phân tích lỗi UX cụ thể nhìn thấy trực tiếp trên ảnh mốc

1. **`01-today.png` (`/today`) — Mất trọng tâm, bị `StudyHome` chèn đè lên sân khấu:**
   - Khối `StudyHome` (viền mỏng rời rạc, chứa dropdown `<select>` thô `Theo sổ và lịch ôn`, 2 nút `Mục lục 350 bài` / `Chọn lộ trình`, và dòng 3 link chữ vàng) **chiếm trọn nửa trên màn hình**, đẩy Hero thực hành (`Căn nhịp tiếng vỗ tay` + đồng hồ timing + VU meter + `Khởi động tai và nhịp`) **bị cắt nửa dưới ở mép `900px`**.
   - Người học mất > 2 giây để biết nút `Play / Nghe mẫu` chính nằm ở đâu vì có tới 2 CTA vàng nổi cạnh tranh nhau (`Mở bài · Z01.01 →` và `Bắt đầu học →`).

2. **`02-skill-map.png` (`/learn`) — Trùng lặp 100% với `/today` & giấu mất Skill Map:**
   - Nửa trên màn hình là **bản sao y hệt** của `StudyHome` bên `/today`!
   - Toàn bộ Bản đồ 65 kỹ năng (Constellation / Skill Map) bị đẩy **hoàn toàn ra ngoài vùng nhìn `900px`**. Thay vào đó, người dùng thấy 1 dãy 6 link chữ `BỔ TRỢ` dài ngoằng và 1 ô văn bản `Bạn đang ở đây`. Trang kéo dài tới **`5.622px`** — cảm giác giống tài liệu wiki hơn là DAW Skill Map.

3. **`03-selfstudy-index.png` (`/learn/self`) — Lệch bảng màu nặng, lỗi hiển thị dấu chấm lẻ & tường chữ:**
   - Khối `Hồ sơ làm nhạc / Tên dự án / Mở sổ trên máy` bị rò CSS cũ `selfstudy.css`/`night.css` với **nền xanh navy (`#162038`)** lạc quẻ hoàn toàn với nền đen `#070709`.
   - Dưới dòng `Bạn muốn làm gì hôm nay?`, 3 link chữ (`Thử làm nhạc ngay`, `Tạo demo 60–90 giây`, `Phối cho ca sĩ · Mô phỏng`) bị **rớt dấu chấm `.` đứng lẻ loi thành dòng riêng** giữa các mục — lỗi trình bày rất rõ bằng mắt thường.
   - Hai thanh accordion (`▸ Chọn điểm bắt đầu khác`, `▸ Kiểm tra trình độ`) trải rộng 100% chiều ngang (`~1.150px`) tạo mảng đen trống rỗng, phía dưới là 4 ô lọc thô và `396` đường link kéo dài `4.309px`.

4. **`04-selfstudy-lesson.png` (`/learn/self/Z01.01`) — Trống 45% màn hình & 0 tương tác âm thanh:**
   - **Nửa dưới màn hình (`~45%` diện tích) là khoảng đen trống hoàn toàn** vì bài học khóa phần thực hành sau form nhập `Hồ sơ làm nhạc / Tên dự án`.
   - Dải highlight mục tiêu bài dùng **nền tím-xanh nhạt cũ (`#262b4a`)** và khung mở sổ dùng nền xanh navy cũ — lệch hoàn toàn ngôn ngữ màu.
   - Mở vào bài học âm nhạc nhưng **không có bất kỳ nút nghe, sóng âm hay công cụ tương tác nào** trong màn hình đầu tiên (vi phạm nguyên tắc *Sound First, Text Second*).

5. **`05-daily-practice.png` (`/practice`) — Gần chất DAW nhất nhưng lộ nhiều control thô & tràn 100vh:**
   - **4 thanh trượt `<input type="range">` mặc định trình duyệt** lộ rõ trên thanh scrub, nút âm lượng, và thanh `Swing 0%` trong Hộp trống 12-Pad.
   - Các ô số `Đầu (s) [0] Cuối (s) [4]`, `Hz [2500] dB [0.0] Q [1.0]`, `BPM [100]` là `<input type="number">` đóng khung khô cứng thay vì rotary knob / số kéo dọc có `JetBrains Mono` + `tabular-nums`.
   - Sóng âm và EQ vẽ bằng SVG tĩnh (`canvases = 0`), toàn bộ dùng đơn sắc vàng champagne nên **không phân biệt mã màu miền âm thanh** (Rhythm `#F59E0B`, Mixing/EQ `#A78BFA`, Safe `#22C55E`).
   - Dư khoảng đen trống bên dưới khối `Tuần này` ở cột phải, trong khi bên dưới lưới chính lại bị nhồi thêm tiêu đề `Bài tập khác` + 6 link + `<MixCoach ear />` đẩy tổng chiều cao lên `1.352px`.

6. **`06-mixcoach-analyzer.png` (`/studio/analyze`) — Sập bố cục thành form AI & lộ chi tiết kỹ thuật nội bộ:**
   - Khi chưa chọn tệp, class `.waitingForFile` làm **biến mất hoàn toàn cột Audio Inspector / Meter / Logarithmic Spectrum** — toàn trang biến thành 1 form chat dài sọc đơn điệu, hở ~22% nền đen trống ở đáy.
   - **Vi phạm trực tiếp `AGENTS.md` mục 6 (lộ tùy chọn dev/nội bộ cho người học):** hiển thị ngay trên sân khấu chính 2 checkbox `☐ Dùng Ollama trên máy` và `☐ Thử xếp hạng MiniLM`, kèm hàng loạt dropdown (`FL Studio`, `Gemini · gia sư`, `Mới học`), 2 ô input dài và 4 thanh accordion rộng hết khổ.
   - Nút `← Studio` + tiêu đề `Phân tích âm thanh` (`18px`) + dòng thông số kỹ thuật bị ép dính trên 1 hàng hẹp phía trên.

7. **`07-piano-roll.png` (`/practice/triad`) — Tràn chiều cao `1.054px` & bị cắt chữ trong ô số:**
   - Do xếp chồng **3 thanh công cụ ở trên + 2 thanh công cụ ở dưới**, chiều cao vượt lên `1.054px` làm dải `Chọn nốt / MIDI / Bắt đầu / Độ dài / Velocity` bị cắt sát mép dưới `900px`.
   - Giá trị `4800` trong ô `Độ dài` bị **cắt hụt chiều ngang** (hiển thị gần như `480(`).
   - Thiếu màu điểm nhấn Hòa âm/MIDI (`#38BDF8` Cyan) và vẫn dùng `44` DOM button thay vì Canvas 60fps.

8. **`08-studio-hub.png` (`/studio`) — "Bãi link" 8 nút ở đầu trang & đẩy DAW xuống dưới nếp gấp:**
   - Đỉnh trang đổ ra **8 nút điều hướng** (nhiều nút trùng hệt sidebar bên trái như `Đối chiếu A/B và ABX`, `Portfolio và bàn giao`).
   - Toàn bộ vùng nhìn `1440×900` chỉ thấy dropdown `Nhiệm vụ / Phong cách`, thanh `Gợi ý` rộng `1.150px` và hàng nút pattern — **phần Channel Rack / Step Sequencer bị đẩy tuột xuống dưới** (tổng cao `2.340px`).

---

## 4. Kế hoạch Cắt gọn & Nâng cấp Giao diện Đề xuất (Chờ duyệt)

Đề xuất triển khai thành **4 đợt gọn, có kiểm chứng ảnh chụp `1440×900` & `1280×720` và test E2E sau từng đợt**:

### Đợt A — Nền móng Pro-Audio Shell & Design Tokens (Không phá màn cũ)
1. Cài/nhúng font **`JetBrains Mono`** (cùng `Be Vietnam Pro`) và tạo `frontend/src/styles/tokens.css` theo đúng chuẩn `AGENTS.md`:
   - Bề mặt: `--bg-canvas: #0B0D11`, `--bg-panel: #13161C`, `--bg-elevated: #1B1F28`, `--bg-control: #242936`, viền `rgba(255,255,255,0.08)` / `0.22`.
   - Điểm nhấn theo miền: Rhythm `#F59E0B`, Harmony `#38BDF8`, Mixing/EQ `#A78BFA`, Metering `#22C55E / #EAB308 / #EF4444`.
   - Ép `font-variant-numeric: tabular-nums` + `JetBrains Mono` cho mọi chỉ số BPM, Hz, dB, LUFS, ms, timecode.
2. Bọc `style.css` → `night.css` → `glow.css` → `design10.css` → `aurora.css` vào `@layer legacy` để các màn hình nâng cấp viết bằng `*.module.css` hoàn toàn sạch `0` `!important`.
3. Dựng **100vh Locked Studio Shell** (`shell.module.css`):
   - **Left Icon Rail `64px`** với đúng **5 mục cấp 1** (`Hôm nay`, `Bản đồ`, `Phòng tập`, `Mix Studio`, `Kho lưu` / Vault) — gỡ 5 link phụ bị trùng ở sidebar.
   - **Top Transport Bar `52px`** thống nhất (Play/Stop, Loop, BPM, Key, Timecode, Session Progress + `Ctrl+K`).
   - **Bottom Utility & Shortcut Strip `34px`** (`[Space] Play · [1/2/3] A/B/X · [L] Loop · [Enter] Kiểm tra`).
4. Xây bộ **4 Custom Audio Controls** dùng chung (`controls.module.css`) để thay thế toàn bộ `<audio>` thô và `<input type="range">` thô: `TransportScrubber` (Canvas), `RotaryKnob` (kéo dọc + double-click reset + tooltip số), `AbxHardwareSwitch` (`1/2/3`), `PeakLufsMeter` (Canvas 60fps có vạch `-6 dB` & `0 dB`).

### Đợt B — Dọn trùng lặp & Nâng cấp 2 màn hình lõi thực hành (`Practice Lab` & `Mix Studio`)
1. **`Practice Lab` (`/practice` — gom `Daily.tsx` + chuyển đổi chế độ trong cùng 100vh):**
   - Khóa gọn trong `100vh` (bỏ mục `Bài tập khác` dài dòng và bỏ `<MixCoach ear />` bị nhồi dưới đáy — chuyển sang ngăn Right Mentor/Inspector Dock `320px`).
   - Nâng cấp Waveform/Playhead & Spectrum Analyzer lên **HTML5 Canvas 60fps** (`requestAnimationFrame`), thay toàn bộ 4 `<input type="range">` & ô số thô bằng `RotaryKnob` / `TransportScrubber`.
   - Áp màu miền chuẩn: EQ/ABX dùng Violet `#A78BFA`, Drum Matrix dùng Amber `#F59E0B`, Mastery/Safe dùng Emerald `#22C55E`.
   - Đưa switcher chọn bài tập (`ABX EQ`, `Piano Roll`, `Clap Timing`, `Drum Lab`) lên sub-tab gọn ngay trong Stage thay vì link farm.
2. **`Mix Studio` (`/studio/analyze` — `Analyzer.tsx` + `MixCoach.tsx`):**
   - Luôn giữ bố cục **2 cột DAW cố định 100vh** ngay cả khi chưa tải tệp (bên trái luôn hiện Drop Bay + 4 ô Meter LUFS/Peak/RMS/Crest + Canvas Logarithmic Spectrum ở trạng thái sẵn sàng/mẫu demo; bên phải là AI MixCoach Inspector + Blind A/B Switcher).
   - **Ẩn toàn bộ tùy chọn kỹ thuật nội bộ** (`Ollama`, `MiniLM`, chọn model, bộ lọc sổ nâng cao) vào ngăn kéo `Cài đặt nâng cao` (popover/drawer), giải phóng 100% sân khấu chính khỏi cảm giác form lập trình.
   - Thay thẻ `<audio>` thô trong `Analyzer.tsx` bằng `TransportScrubber` + nút nghe đoạn đo có phím tắt `Space`.

### Đợt C — Nâng cấp `Today`, `Skill Map` & Dọn `SelfStudy`
1. **Gỡ trùng lặp `StudyHome`:**
   - `/today` khóa gọn `100vh` với 1 Hero thực hành chính có nút **Play ngay (< 2 giây)** + đồng hồ/meter + Today Checklist ở Right Dock (không còn 2 Hero đè nhau).
   - `/learn` hiển thị trực tiếp **Bản đồ 65 Kỹ năng (Skill Map)** dạng lưới tương tác 100vh + Right Inspector Dock chọn bài, không còn `StudyHome` che mất và không kéo dài `5.622px`.
2. **Dọn `SelfStudy` (`/learn/self` & `/learn/self/:id`):**
   - Xóa hoàn toàn các lớp xanh navy cũ rò rỉ từ `selfstudy.css`; sửa lỗi dấu chấm `.` rớt dòng.
   - Cho phép nghe mẫu / xem sơ đồ tương tác **ngay khi mở bài** (không bắt nhập tên `Hồ sơ làm nhạc / Tên dự án` chặn nửa màn hình; tự lưu ngầm vào sổ mặc định trên máy và cho đổi tên sổ trong Vault/Settings).
3. **Tách `Editor` (400 dòng) khỏi `App.tsx`** sang file riêng `ClapEditor.tsx`, và thu gọn `Roll.tsx` vừa khít `100vh` không bị cắt ô `Độ dài`.

### Đợt D — Gỡ rác CSS & Kiểm chuẩn hoàn tất
- Xóa dần các khối đã thay thế trong `aurora.css` và các tệp cũ (`night.css`, `glow.css`, `console.css`, `daily.css`), xóa 9 class chết và 12 biến `:root` chết.
- Chụp lại toàn bộ ảnh `1440×900` và `1280×720` vào `.tmp-ui-review/after/` so sánh trước/sau theo đủ 4 tiêu chí mục 7 của `AGENTS.md` và chạy full Playwright E2E + pytest CI.

---

> **Trạng thái hiện tại:** Đã hoàn tất kiểm toán & chụp mốc hiện trạng. **Dừng lại chờ bạn chốt phương án (và thứ tự ưu tiên Đợt A → B → C → D)** trước khi bắt tay sửa mã nguồn giao diện.
