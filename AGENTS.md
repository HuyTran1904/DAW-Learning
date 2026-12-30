# Engineering agreement
Keep DSP independent of Streamlit. Use typed functions and deterministic fixtures. Every observation needs evidence, a limitation and a repeatable listening or measurement check. Keep audio local. Never infer mastery from one submission. Run the tests and update TASKS.md after each slice.

## Product Scope & V1 Freeze
- **Primary product (V2):** `frontend/` (React + TypeScript) and `api/` (FastAPI) plus shared domain/DSP modules in `coach/`.
- **Frozen legacy surface (V1 Streamlit):** `app.py`, `coach/*_ui.py`, and `coach/assets/studio.css` are frozen. Keep them intact only so legacy tests do not break; do **not** add new features or UI enhancements to V1 Streamlit.

## Anti-Bloat & Module Hygiene
- **No versioned/turn-numbered backend files:** Do not create new backend `.py` modules with version or chat-turn numeric suffixes (such as `*17.py`, `turn37.py`, `review18.py`). Update or extend the appropriate domain module directly.
- **No unbounded CSS appending:** Do not append ad-hoc rules directly to the end of `frontend/src/aurora.css`; organize styles by design tokens and scoped feature CSS modules.

AGENTS.md — DAW-Learning Studio UI/UX & Motion Contract

You are building DAW-Learning, an interactive music production and ear-training web application.
This is NOT a SaaS dashboard, blog, or marketing landing page. It must look, feel, and respond like a modern Pro-Audio workstation (inspired by Ableton Learning Music, SoundGym, Melodics, and FabFilter Pro-Q).

1. Core UX Philosophy (Non-Negotiable)

Sound First, Text Second: Every musical concept must be tied to an interactive control (slider, knob, sequencer, EQ node, A/B toggle). Never write explanatory paragraphs longer than 3 lines on the main stage.

Zero Dead Space: Avoid oversized padding, floating marketing cards, or long vertical scrolling on practice/studio screens. Pack information with clean, hardware-like density.

Instant Tactile Feedback: Audio triggers, pad hits, and A/B switches must feel instantaneous. Never block user input with slow decorative animations.

Preserve Backend Separation: Keep all audio analysis, curriculum, and AI coaching logic in /api. The frontend is a low-latency interactive studio layer consuming /api.

2. Design Tokens (Pro-Audio Dark Surface System)

Never use pure #000000 backgrounds or generic neon purple/blue SaaS gradients.

Surfaces & Borders

--bg-canvas: #0B0D11 (App outer frame / deep recess)

--bg-panel: #13161C (Primary panels, sidebars, transport bar)

--bg-elevated: #1B1F28 (Interactive modules, active cards, modals)

--bg-control: #242936 (Buttons, inactive pads, inputs)

--border-subtle: rgba(255, 255, 255, 0.08) (1px crisp hardware dividers)

--border-active: rgba(255, 255, 255, 0.22) (Focused or hovered controls)

Text Hierarchy

--text-primary: #F3F5F8 (Headings, active values)

--text-secondary: #9AA3B2 (Labels, short instructions)

--text-muted: #636C7E (Grid markers, disabled states, shortcut hints)

Semantic Audio Accents (Use strictly by domain)

Rhythm / Drums / Tempo: #F59E0B (Amber)

Harmony / MIDI / Pitch: #38BDF8 (Cyan)

Mixing / EQ / Spectrum: #A78BFA (Violet)

Signal / Metering / Feedback:

Safe / Correct: #22C55E (Emerald)

Warning / Headroom: #EAB308 (Yellow)

Clipping / Error: #EF4444 (Red)

Typography

UI & Vietnamese Copy: 'Be Vietnam Pro', 'Inter', system-ui, sans-serif (Must render Vietnamese diacritics cleanly).

Numeric Readouts & Telemetry: 'JetBrains Mono', 'Geist Mono', monospace with font-variant-numeric: tabular-nums; REQUIRED on all BPM, Hz, dB, LUFS, percentages, and timecodes (00:12.4) so numbers never jitter during playback.

3. Single-Viewport Workspace Layout (100vh)

All core learning screens (Practice Lab, Mix Studio, Skill Map) MUST use a locked 100vh CSS Grid with internal scrolling only where necessary:

+------+---------------------------------------------------+------------------+
| Rail | Top Transport Bar (52px): Play, Loop, BPM, Key    | Session Progress |
| 64px +---------------------------------------------------+------------------+
|      |                                                   |                  |
| 5    |         Center Interactive Stage (65-70%)         | Right Mentor /   |
| Core |   (Waveform / Spectrum / Piano Roll / ABX Pad)    | Inspector Dock   |
| Nav  |                                                   | (300px - 340px)  |
| Icons|                                                   |                  |
|      +---------------------------------------------------+------------------+
|      | Bottom Utility & Shortcut Strip (34px): [Space] Play  [1/2] A/B  [L] |
+------+---------------------------------------------------+------------------+


Navigation Architecture (Max 5 Top-Level Items in Left Rail)

Today (Daily practice, streaks, quick start)

Skill Map (Curriculum tree & diagnostics)

Practice Lab (ABX, ear training, beat lab, cadence/MIDI drills)

Mix Studio (Audio upload, spectrum analyzer, AI MixCoach, grading)

Vault (Saved projects, history, coach notes)

4. Motion & Animation Budget

Signal-Driven Motion (60fps): Playheads, VU/Peak meters, waveforms, and spectrum analyzers MUST render via HTML5 Canvas + requestAnimationFrame driven by Web Audio API / Tone.js. Never animate audio meters with React state re-renders.

Tactile Instrument Feedback (0ms – 50ms): Drum pads, MIDI keys, A/B toggles, and Play/Stop buttons must respond immediately on pointerdown / keydown.

UI Transitions (150ms – 200ms ease-out): Use subtle opacity/transform transitions only for drawer toggles, tab switches, or grading feedback badges.

FORBIDDEN Animations: No scroll-reveal text, no bouncing cards, no slow page fades (>250ms), no decorative background blobs.

5. Audio Component Standards

NEVER use raw browser <audio> elements or unstyled <input type="range"> sliders.

Custom Controls Required:

Transport Bar: Play/Pause, Stop, Loop region toggle, BPM stepper, and Monospace timecode.

Rotary Knobs / Faders: Support vertical mouse-drag adjustment, double-click to reset to default, and live numeric tooltip.

A/B/X Switcher: Hardware-style illuminated buttons with keyboard shortcuts (1, 2, 3 or A, B, X).

Meters: Segmented or smooth Peak/LUFS meters with clear -6 dB and 0 dB markers.

6. Anti-Patterns (Strict Prohibitions)

Do NOT generate walls of text or multi-paragraph tutorials inside the workspace.

Do NOT leave empty whitespace gaps or uneven card heights.

Do NOT expose raw backend filenames, internal IDs, or developer debug dumps in the UI.

Do NOT require mouse-only interaction for repetitive drills—always wire keyboard shortcuts (Space, L, 1/2, Enter).

7. Mandatory Visual Review Loop

After implementing or modifying any UI screen, verify against this checklist (ideally by inspecting a rendered desktop screenshot at 1440x900 and 1280x720):

Does the entire primary workspace fit cleanly in 100vh without awkward outer scrollbars?

Can a user identify the Play button and the main interactive audio stage within 2 seconds?

Are all numeric values (BPM, dB, Hz, time) aligned with tabular-nums?

Is every border, label, and active state clearly legible against #13161C / #1B1F28 surfaces?