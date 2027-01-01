# Engineering agreement
Keep DSP independent of Streamlit. Use typed functions and deterministic fixtures. Every observation needs evidence, a limitation and a repeatable listening or measurement check. Keep audio local. Never infer mastery from one submission. Run the tests and update TASKS.md after each slice.

## Product Scope & V1 Freeze
- **Primary product (V2):** `frontend/` (React + TypeScript) and `api/` (FastAPI) plus shared domain/DSP modules in `coach/`.
- **Frozen legacy surface (V1 Streamlit):** `app.py`, `coach/*_ui.py`, and `coach/assets/studio.css` are frozen. Keep them intact only so legacy tests do not break; do **not** add new features or UI enhancements to V1 Streamlit.

## Anti-Bloat & Module Hygiene
- **No versioned/turn-numbered backend files:** Do not create new backend `.py` modules with version or chat-turn numeric suffixes (such as `*17.py`, `turn37.py`, `review18.py`). Update or extend the appropriate domain module directly.
- **No unbounded CSS appending:** Do not append ad-hoc rules directly to the end of `frontend/src/aurora.css`; organize styles by design tokens (`frontend/src/styles/tokens.css`) and scoped feature CSS files.

---

# AGENTS.md — DAW-Learning **Calm Studio** Design System & Motion Contract

**Calm Studio** (minimalist, eye-friendly, generous breathing room in the spirit of Linear + Apple Music + Ableton Learning Music) is the **single Design System** for the entire V2 application (`frontend/`).

This is NOT a flashy SaaS dashboard or neon game UI. It must feel calm, precise, tactile, and comfortable for 60–90 minute ear-training and music production sessions.

## 1. Core UX Philosophy (Non-Negotiable)

- **Sound First, Text Second:** Every musical concept must be tied to an interactive control (play trigger, A/B/X switcher, EQ curve, 16-step grid, piano roll). Never write explanatory paragraphs longer than 3 lines on the main stage.
- **92% Calm Neutral, Zero Visual Noise:** Let typography, spacing, and crisp `1px` hairlines create hierarchy. Reserve saturated color strictly for primary focus, completion state, and real audio signal data.
- **Instant Tactile Feedback:** Audio triggers, pad hits, and A/B switches must respond immediately without blocking animations or continuous flashing indicators.
- **Preserve Backend Separation:** Keep all audio analysis, curriculum, and AI coaching logic in `/api` and `coach/`. The frontend is a low-latency interactive studio layer consuming `/api`.

## 2. Design Tokens (**Calm Studio** — Single Source of Truth in `frontend/src/styles/tokens.css`)

Never use pure `#000000` backgrounds, rainbow card borders, ambient background glow blobs, or generic neon purple/blue SaaS gradients.

### Neutral Surfaces & Hairline Borders (92% of Viewport)
- `--bg-canvas: #0A0C10` (App outer frame / deep recess)
- `--bg-panel: #101319` (Primary panels, sidebars, transport bar, cards)
- `--bg-elevated: #151922` (Interactive modules, active/hovered cards, modals, popovers)
- `--bg-control: #1C212D` (Secondary controls, buttons, inputs)
- `--border-subtle: rgba(255, 255, 255, 0.06)` (1px crisp hairline dividers)
- `--border-active: rgba(255, 255, 255, 0.14)` (Hovered or focused controls)

### Text Hierarchy
- `--text-primary: #F3F5F8` (Headings, active values)
- `--text-secondary: #9CA6B8` (Labels, concise instructions)
- `--text-muted: #667085` (Grid markers, metadata, disabled states, shortcut hints)

### Single Primary Accent & Completion State
- **Primary Accent — Champagne (`#E5C17A`):** Used strictly for the primary action CTA and active/selected states.
- **Completed / Pass — Calm Emerald (`#34D399`):** Used strictly for completed steps, passed checks, and safe targets.

### Semantic Audio Accents (Strictly for Real Signal Data Only)
Use Cyan (`#38BDF8`), Amber (`#F59E0B`), Violet (`#A78BFA`), and Red (`#EF4444`) **only** inside real audio signal data (EQ curves, spectrum analyzers, dB/LUFS meters, 16-step rhythm grids, active signal patch cables). **NEVER** paint rainbow borders or colored sidebars onto text cards, navigation rails, or lists.

### Typography
- **UI & Vietnamese Copy:** `'Be Vietnam Pro', 'Plus Jakarta Sans', system-ui, sans-serif` (Must render Vietnamese diacritics cleanly with relaxed line-height).
- **Numeric Readouts & Telemetry:** `'JetBrains Mono', ui-monospace, monospace` with `font-variant-numeric: tabular-nums;` REQUIRED on all BPM, Hz, dB, LUFS, percentages, durations, counts, and timecodes (`00:12.4`) so numbers never jitter.

## 3. Single-Viewport Workspace Layout (`100vh`)

All core desktop workspaces MUST use a locked `100vh` CSS Grid (`68px` Left Rail + `54px` Top Bar + Internal Scroll Stage + `34px` Bottom Shortcut Strip) with no outer horizontal or nested scrollbars:

```text
+------+---------------------------------------------------+------------------+
| Rail | Top Session Bar (54px): Route Context, Search, XP | Primary Action   |
| 68px +---------------------------------------------------+------------------+
|      |                                                   |                  |
| 5    |         Center Interactive Stage (65-70%)         | Right Mentor /   |
| Core |   (Patch Bay / Waveform / Spectrum / ABX Console) | Inspector Dock   |
| Nav  |                                                   | (320px - 340px)  |
| Icons|                                                   |                  |
|      +---------------------------------------------------+------------------+
|      | Bottom Utility & Shortcut Strip (34px): Context-Aware Shortcuts      |
+------+---------------------------------------------------+------------------+
```

Navigation Architecture (Max 5 Top-Level Items in Left Rail):
1. `Hôm nay` (`/today` — Daily practice, streaks, quick start)
2. `Học tập` (`/learn` — 65-skill Patch Bay & Tier Grid)
3. `Luyện tập` (`/practice` — ABX, ear training, drum/MIDI drills)
4. `Studio` (`/studio` — Mix Studio, audio analyzer, AI MixCoach)
5. `Tiến độ` (`/progress` — Saved projects, calendar, history)

## 4. Calm Tactile Motion Budget (60fps GPU)

- **Shared Easing:** `cubic-bezier(0.22, 1, 0.36, 1)` on GPU-composited properties only (`transform`, `opacity`, `stroke-dashoffset`).
- **Tactile Press Feedback (`45ms`):** Interactive buttons and toggles respond immediately with `transform: scale(0.98)` in `45ms`.
- **UI Hover & Panel Transitions (`140ms – 160ms`):** Subtle border/surface elevation and smooth view crossfades (`150ms – 180ms`).
- **Signal-Driven Motion (60fps):** Playheads, VU/Peak meters, waveforms, and spectrum analyzers render via HTML5 Canvas + `requestAnimationFrame` driven by Web Audio API.
- **FORBIDDEN Animations:** No continuously blinking/pulsing LEDs, no heavy neon outer glows, no bouncing cards, no scroll-reveal text, no slow page fades (`> 250ms`), no decorative background blobs.
- **Accessibility:** Always provide crisp `:focus-visible` outlines (`2px solid rgba(229, 193, 122, 0.65)`) and `@media (prefers-reduced-motion: reduce)`.

## 5. Audio Component Standards

- NEVER use raw browser `<audio>` elements or unstyled `<input type="range">` sliders on V2 upgraded screens.
- Always wire keyboard shortcuts (`Space`, `1/2/3`, `↑↓←→`, `/`, `Enter`, `Ctrl+K`, `Esc`) and display only shortcuts that work on the active route.

## 6. Anti-Patterns (Strict Prohibitions)

- Do NOT generate walls of text or duplicate competing Champagne CTAs on the same screen.
- Do NOT paint rainbow borders/stripes onto text cards or unselected curriculum nodes.
- Do NOT hardcode fake audio metrics (`-14.2 LUFS`, `-1.1 dB`) as real measurements; show `—` or explicitly label reference presets when no measurement is saved.
- Do NOT expose raw backend filenames, internal IDs, or developer debug dumps in the UI.

## 7. Mandatory Visual Review Loop

After implementing or modifying any UI screen, verify against this checklist via desktop screenshots at `1440x900` (and `1280x720` when applicable):
- Does the entire primary workspace fit cleanly in `100vh` without outer scrollbars or bottom clipping?
- Is 92% of the UI calm neutral (`#0A0C10` / `#101319` / `#151922`) with `#E5C17A` Champagne reserved for primary focus?
- Are all numeric values (`BPM`, `dB`, `Hz`, `LUFS`, time, counts) aligned with `tabular-nums`?
- Are all borders, labels, meters, and active states crisp and legible with zero console errors?
