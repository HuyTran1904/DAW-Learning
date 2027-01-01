import { useEffect, useState, useRef } from "react";
import { Link } from "react-router-dom";
import { usePlayer } from "./audio";
import { request } from "./http";
import type { Exercise, Note, Score, Result } from "./models";
import "./styles/roll-calm.css";

type Kind = "bass" | "triad";
type ScaleMode = "none" | "cmaj" | "amin";
type AuditionTrack = "Piano" | "Bass";

const BLACK_SEMITONES = new Set([1, 3, 6, 8, 10]);
const SCALE_NOTES: Record<ScaleMode, Set<number>> = {
  none: new Set(),
  cmaj: new Set([0, 2, 4, 5, 7, 9, 11]),
  amin: new Set([9, 11, 0, 2, 4, 5, 7]),
};
const isBlackKey = (p: number) => BLACK_SEMITONES.has(p % 12);

const NOTE_NAMES_VN: Record<number, string> = {
  0: "Đô",
  1: "Đô thăng",
  2: "Rê",
  3: "Rê thăng",
  4: "Mi",
  5: "Fa",
  6: "Fa thăng",
  7: "Sol",
  8: "Sol thăng",
  9: "La",
  10: "La thăng",
  11: "Si",
};

const INTERVAL_TAGS: Record<number, string> = {
  0: "Gốc",
  3: "3m",
  4: "3M",
  5: "4P",
  7: "5P",
  8: "6m",
  9: "6M",
  10: "7m",
  11: "7M",
  12: "8P",
};

const INTERVAL_VERBOSE: Record<string, string> = {
  Gốc: "Gốc (Root)",
  "3M": "Quãng 3 trưởng",
  "3m": "Quãng 3 thứ",
  "4P": "Quãng 4 đúng",
  "5P": "Quãng 5 đúng",
  "6m": "Quãng 6 thứ",
  "6M": "Quãng 6 trưởng",
  "7m": "Quãng 7 thứ",
  "7M": "Quãng 7 trưởng",
  "8P": "Quãng 8 đúng",
};

const name = (p: number) =>
  ["C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B"][p % 12] +
  (Math.floor(p / 12) - 1);

function formatBarBeatTick(tick: number, ppq: number): string {
  const bar = Math.floor(tick / (ppq * 4)) + 1;
  const rem = tick % (ppq * 4);
  const beat = Math.floor(rem / ppq) + 1;
  const sub = Math.round(((rem % ppq) / ppq) * 1000);
  return `${bar}:${beat}:${String(sub).padStart(3, "0")}`;
}

function analyzeHarmony(notes: Note[], focusTick = 0) {
  const active = notes
    .filter((n) => n.tick <= focusTick && focusTick < n.tick + n.length)
    .sort((a, b) => a.pitch - b.pitch);
  const rawGroup = active.length
    ? active
    : [...notes].sort((a, b) => a.pitch - b.pitch);
  const group = [
    ...new Map(rawGroup.map((n) => [n.pitch, n])).values(),
  ].slice(0, 6);
  if (!group.length) {
    return {
      headline: "Chưa có nốt trên lưới",
      subline: "Nhấp vào lưới bên phải phím đàn để đặt nốt MIDI",
      chordShort: "Trống",
      roles: new Map<number, string>(),
    };
  }
  const root = group[0].pitch;
  const roles = new Map<number, string>();
  const semitones = new Set<number>();
  for (const n of group) {
    const diff = (((n.pitch - root) % 12) + 12) % 12;
    semitones.add(diff);
    roles.set(
      n.pitch,
      n.pitch === root
        ? "Gốc"
        : INTERVAL_TAGS[n.pitch - root] || INTERVAL_TAGS[diff] || `+${diff}`,
    );
  }
  const rootEn = [
    "C",
    "C♯",
    "D",
    "D♯",
    "E",
    "F",
    "F♯",
    "G",
    "G♯",
    "A",
    "A♯",
    "B",
  ][root % 12];
  const rootVn = NOTE_NAMES_VN[root % 12] || rootEn;
  const noteList = group.map((n) => name(n.pitch)).join(" – ");

  if (semitones.has(4) && semitones.has(7)) {
    return {
      headline: `${rootVn} trưởng · ${noteList}`,
      subline: `${rootEn} Major · Gốc + 3M + 5P`,
      chordShort: `${rootEn} Maj`,
      roles,
    };
  }
  if (semitones.has(3) && semitones.has(7)) {
    return {
      headline: `${rootVn} thứ · ${noteList}`,
      subline: `${rootEn} Minor · Gốc + 3m + 5P`,
      chordShort: `${rootEn} Min`,
      roles,
    };
  }
  if (group.length >= 2) {
    return {
      headline: `Tổ hợp ${noteList}`,
      subline: `Gốc ${name(root)} · ${group.length} nốt`,
      chordShort: `${name(root)} (${group.length})`,
      roles,
    };
  }
  return {
    headline: `Nốt đơn ${name(root)} (${rootVn})`,
    subline: `MIDI ${root} · Thêm quãng 3 & 5 để dựng hợp âm`,
    chordShort: name(root),
    roles,
  };
}

const clamp = (n: number, min: number, max: number) =>
  Math.min(max, Math.max(min, Math.round(n)));

export async function download(url: string, body: unknown, file: string) {
  const response = await fetch("/api/v1/" + url, {
    method: "POST",
    headers: { "x-classroom": "1", "content-type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) throw Error();
  const link = document.createElement("a");
  link.href = URL.createObjectURL(await response.blob());
  link.download = file;
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
}

export function Roll({ kind, refresh }: { kind: Kind; refresh: () => void }) {
  const url = "exercises/" + kind;
  const [data, set] = useState<Exercise>(),
    [status, say] = useState(""),
    [busy, wait] = useState(false);
  const attempt = useRef("");
  const bass = kind === "bass";
  function load() {
    request<Exercise>(url)
      .then(set)
      .catch(() => say("Không mở được bài"));
  }
  useEffect(load, [url]);
  if (!data)
    return status ? (
      <button onClick={load}>Thử lại</button>
    ) : (
      <p className="calmRollLoading">Đang mở Piano Roll…</p>
    );
  const { draft, target, initial, results } = data;
  async function save(score: Score) {
    if (busy || !data) return;
    const local = { ...draft, score, step: 1 };
    attempt.current = "";
    wait(true);
    set({ ...data, draft: local });
    say("Đang lưu…");
    try {
      const saved = await request<typeof draft>(url, "PUT", local);
      set({ ...data, draft: saved });
      say("Đã lưu nháp");
    } catch (e) {
      say(
        e instanceof Error && e.message === "conflict"
          ? "Tab khác đã lưu. Hãy xuất MIDI trước khi tải lại."
          : "Chưa lưu",
      );
    } finally {
      wait(false);
    }
  }
  async function submit() {
    if (!data) return;
    wait(true);
    attempt.current ||= crypto.randomUUID();
    try {
      const r = await request<Result>("attempts", "POST", {
        attempt_id: attempt.current,
        lesson: bass ? "bass_808" : "piano_triads",
        exercise: kind,
        content: 1,
        draft,
      });
      set({
        ...data,
        results: [r, ...results],
        draft: { ...draft, step: 4, revision: r.revision },
      });
      say("Đã lưu kết quả");
      refresh();
    } catch (e) {
      say(
        e instanceof Error && e.message === "conflict"
          ? "Tab khác đã lưu. Hãy xuất MIDI trước khi tải lại."
          : "Chưa nộp được. Thử lại.",
      );
    } finally {
      wait(false);
    }
  }
  const result = draft.step === 4 ? results[0] : null;
  return (
    <div className="calmRollWorkspace">
      <div className="calmRollTaskBanner">
        <div className="calmRollTaskLeft">
          <Link className="calmRollBackBtn" to="/practice">
            ← Luyện tập
          </Link>
          <h1 className="calmRollTaskTitle">
            {bass ? "Rút ngắn nốt bass" : "Dựng hợp âm Đô trưởng"}
          </h1>
          <span className="calmRollTaskDesc">
            {bass
              ? "Cắt đuôi nốt La để không chồng lên Đô ở phách 2."
              : "Thêm Mi và Sol vào Đô cùng phách 1, dài 2 phách."}
          </span>
        </div>

        <div className="calmRollTaskRight">
          {status ? (
            <span className="calmRollSavePill" role="status">
              {status}
            </span>
          ) : (
            <span className="srOnlyStatus" role="status">
              {status}
            </span>
          )}
          {status === "Chưa lưu" && (
            <button
              type="button"
              className="calmRollGhostBtn"
              onClick={() => save(draft.score)}
            >
              Thử lưu lại
            </button>
          )}
          <details className="calmRollHintPop">
            <summary>Gợi ý FL</summary>
            <p>
              {bass
                ? "Trong Piano Roll, kéo mép phải nốt MIDI 33 về đúng phách 2."
                : "Trong Piano Roll, vẽ 60, 64 và 67 ở tick 0, dài 2 × PPQ."}{" "}
              Đối chiếu số MIDI vì tên quãng tám có thể khác. Dung sai ±10 ms.
            </p>
          </details>
          {!result && (
            <button
              type="button"
              className="calmRollPrimaryCta"
              disabled={
                busy || status === "Chưa lưu" || status.startsWith("Tab khác")
              }
              onClick={submit}
            >
              Kiểm tra bài
            </button>
          )}
        </div>
      </div>

      {result && (
        <section
          className={
            "calmRollResultBanner" + (result.passed ? " isPass" : " isRetry")
          }
        >
          <div>
            <strong>
              {result.passed ? "Đạt mục tiêu bài này" : "Cần thử lại"}
            </strong>{" "}
            <span>{result.message}</span>
            <small>
              Chỉ xét mẫu này. Nghe lại hai bản ở cùng tempo.{" "}
              {result.xp ? "+" + result.xp + " XP" : ""}
            </small>
          </div>
          <Link className="calmRollPrimaryCta" to="/practice">
            Về Luyện tập
          </Link>
        </section>
      )}

      <Piano
        score={draft.score}
        initial={initial}
        target={target}
        previous={results[result ? 1 : 0]?.score}
        save={save}
        busy={busy}
      />
    </div>
  );
}

type Props = {
  score: Score;
  target: Score;
  initial: Score;
  previous?: Score;
  save: (score: Score) => void;
  busy: boolean;
};

const ZOOM_STEPS = [1, 1.5, 2, 3] as const;

export function Piano({ score, target, initial, previous, save, busy }: Props) {
  const player = usePlayer();
  const [ids, select] = useState<number[]>([0]),
    [undo, past] = useState<Score[]>([]),
    [redo, future] = useState<Score[]>([]);
  const [snap, grid] = useState(16),
    [zoom, scale] = useState(1),
    [click, metro] = useState(false),
    [multi, toggle] = useState(false);
  const [from, start] = useState(1),
    [to, end] = useState(4),
    [loopOn, setLoopOn] = useState(true),
    [scaleMode, setScaleMode] = useState<ScaleMode>("cmaj"),
    [showVelocity, setShowVelocity] = useState(true),
    [auditionVoice, setAuditionVoice] = useState<AuditionTrack>(() =>
      initial.notes.some((n) => n.track === "Bass") ? "Bass" : "Piano",
    ),
    [error, warn] = useState("");
  const scrollBoxRef = useRef<HTMLDivElement>(null);
  const [baseGridWidth, setBaseGridWidth] = useState(1040);

  useEffect(() => {
    const el = scrollBoxRef.current;
    if (!el) return;
    const measureWidth = () => {
      const w = el.clientWidth;
      if (w > 220) {
        setBaseGridWidth(Math.max(560, w - 82));
      }
    };
    measureWidth();
    if (typeof ResizeObserver !== "undefined") {
      const ro = new ResizeObserver(measureWidth);
      ro.observe(el);
      return () => ro.disconnect();
    }
  }, []);

  const bass = initial.notes.find((n) => n.track === "Bass");
  const [ghost, drag] = useState<Score>();
  const origin = useRef<{
    x: number;
    y: number;
    index: number;
    resize: boolean;
  } | null>(null);
  const { ppq, notes } = score,
    total = ppq * 4,
    unit = snap ? total / snap : 1;
  const chosen = notes[ids[0]],
    width = Math.round(baseGridWidth * zoom),
    low = (bass || initial.notes[0]).pitch - 3,
    high = low + 14;
  const liveScore =
    player.playing === "Nghe mẫu"
      ? target
      : player.playing === "Lần trước" && previous
        ? previous
        : ghost || score;
  const playTick = player.playing ? player.position * total : -1;
  const soundingPitches = new Set(
    player.playing
      ? liveScore.notes
          .filter((n) => playTick >= n.tick && playTick < n.tick + n.length)
          .map((n) => n.pitch)
      : [],
  );
  const harmony = analyzeHarmony((ghost || score).notes, chosen?.tick ?? 0);
  const notePitchSet = new Set((ghost || score).notes.map((n) => n.pitch));
  const scaleSet = SCALE_NOTES[scaleMode];

  function commit(next: Score, remember = true) {
    if (busy || JSON.stringify(next) === JSON.stringify(score)) return;
    player.stop();
    warn("");
    if (remember) {
      past([...undo.slice(-80), score]);
      future([]);
    }
    save(next);
  }
  function travel(back: boolean) {
    const stack = back ? undo : redo;
    if (!stack.length) return;
    past(back ? undo.slice(0, -1) : [...undo, score]);
    future(back ? [...redo, score] : redo.slice(0, -1));
    select([]);
    commit(stack[stack.length - 1], false);
  }
  function change(patch: Partial<Note>) {
    commit({
      ...score,
      notes: notes.map((n, i) => {
        if (!ids.includes(i)) return n;
        const updated = { ...n, ...patch };
        updated.tick = clamp(updated.tick, 0, total - 1);
        updated.length = clamp(updated.length, 1, total - updated.tick);
        return updated;
      }),
    });
  }
  function insert(pitch: number, tick: number) {
    if (notes.length >= 128 || busy) return;
    const note = {
      pitch,
      tick,
      length: Math.min(ppq * 2, total - tick),
      velocity: 96,
      track: initial.notes[0].track,
    };
    select([notes.length]);
    commit({ ...score, notes: [...notes, note] });
  }
  function remove() {
    commit({ ...score, notes: notes.filter((_, i) => !ids.includes(i)) });
    select([]);
  }
  function copy() {
    const added = notes
      .filter((_, i) => ids.includes(i))
      .map((n) => ({ ...n, tick: clamp(n.tick + unit, 0, total - n.length) }));
    if (notes.length + added.length > 128) return;
    select(added.map((_, i) => notes.length + i));
    commit({ ...score, notes: [...notes, ...added] });
  }
  function shifted(dx: number, dy: number, resize = false) {
    return {
      ...score,
      notes: notes.map((n, i) => {
        if (!ids.includes(i)) return n;
        if (resize)
          return { ...n, length: clamp(n.length + dx, 1, total - n.tick) };
        return {
          ...n,
          tick: clamp(n.tick + dx, 0, total - n.length),
          pitch: clamp(n.pitch + dy, 0, 127),
        };
      }),
    };
  }
  async function importFile(file: File) {
    try {
      if (file.size > 65536 || !file.size) throw Error();
      const response = await fetch("/api/v1/midi", {
        method: "POST",
        headers: { "x-classroom": "1" },
        body: file,
      });
      if (!response.ok) throw Error();
      const next: Score = await response.json();
      select([0]);
      commit(next);
    } catch {
      warn("Không đọc được MIDI. Kiểm tra giới hạn tệp bên dưới.");
    }
  }
  function listen(label: string, s: Score, primary = false) {
    return (
      <button
        type="button"
        className={primary ? "calmRollPlayPrimary" : "calmRollCtrlBtn"}
        aria-pressed={player.playing === label}
        onClick={() =>
          player.play(
            { ...s, bpm: score.bpm },
            label,
            loopOn,
            [(from - 1) / 4, to / 4],
            click,
          )
        }
      >
        {player.playing === label ? "■ " : "▶ "}
        {label}
      </button>
    );
  }
  const zoomIdx = ZOOM_STEPS.indexOf(zoom as (typeof ZOOM_STEPS)[number]);
  const chosenRole =
    chosen && !bass ? harmony.roles.get(chosen.pitch) : undefined;
  const ROW_H = 26;
  const RULER_H = 30;
  const KEY_W = 80;

  return (
    <div
      className="roll calmRollModule"
      onKeyDown={(e) => {
        if ((e.target as HTMLElement).matches("input,textarea,select") || busy)
          return;
        if (e.key === "Escape") {
          origin.current = null;
          drag(undefined);
          select([]);
          player.stop();
        } else if (e.key === "Delete") remove();
        else if (e.ctrlKey && e.key === "z") {
          e.preventDefault();
          travel(!e.shiftKey);
        } else if (e.ctrlKey && e.key === "d") {
          e.preventDefault();
          copy();
        } else if (e.key.startsWith("Arrow") && ids.length) {
          e.preventDefault();
          commit(
            shifted(
              e.key === "ArrowLeft" ? -unit : e.key === "ArrowRight" ? unit : 0,
              e.key === "ArrowUp" ? 1 : e.key === "ArrowDown" ? -1 : 0,
            ),
          );
        }
      }}
    >
      <fieldset disabled={busy} className="calmRollFieldset">
        {/* Single-Row Top Control Strip (~48px) */}
        <div className="calmRollTopStrip">
          <div className="calmRollStripGroup">
            {listen("Bản của tôi", score, true)}
            {listen("Nghe mẫu", target, false)}
            {previous && listen("Lần trước", previous, false)}
            <button
              type="button"
              className="calmRollCtrlBtn"
              onClick={player.stop}
            >
              Dừng
            </button>
            <button
              type="button"
              className={"calmRollCtrlBtn" + (loopOn ? " isActive" : "")}
              aria-pressed={loopOn}
              onClick={() => {
                setLoopOn((v) => !v);
                player.stop();
              }}
            >
              Loop
            </button>
            <button
              type="button"
              className={"calmRollCtrlBtn" + (click ? " isActive" : "")}
              aria-pressed={click}
              onClick={() => {
                metro(!click);
                player.stop();
              }}
            >
              Click
            </button>
          </div>

          <div className="calmRollStripGroup">
            <label className="calmInlineControl">
              <span>BPM</span>
              <input
                key={score.bpm}
                type="number"
                defaultValue={score.bpm}
                min="40"
                max="240"
                onBlur={(e) =>
                  commit({ ...score, bpm: clamp(+e.target.value, 40, 240) })
                }
              />
            </label>

            <label className="calmInlineControl">
              <span>Scale</span>
              <select
                aria-label="Scale Highlight"
                value={scaleMode}
                onChange={(e) => setScaleMode(e.target.value as ScaleMode)}
              >
                <option value="cmaj">C Major</option>
                <option value="amin">A Minor</option>
                <option value="none">Tắt</option>
              </select>
            </label>

            <div className="calmSnapSeg" role="group" aria-label="Grid Snap">
              {[
                [4, "1/4"],
                [8, "1/8"],
                [16, "1/16"],
                [0, "Off"],
              ].map(([val, txt]) => (
                <button
                  type="button"
                  key={String(val)}
                  aria-pressed={snap === val}
                  onClick={() => grid(Number(val))}
                >
                  {txt}
                </button>
              ))}
            </div>

            <label className="calmInlineControl">
              <span>Tiếng</span>
              <select
                aria-label="Nhạc cụ nghe thử"
                value={auditionVoice}
                onChange={(e) =>
                  setAuditionVoice(e.target.value as AuditionTrack)
                }
              >
                <option value="Piano">Piano</option>
                <option value="Bass">Bass</option>
              </select>
            </label>

            <div className="calmZoomCompact" aria-hidden="true">
              <button
                type="button"
                onClick={() => {
                  if (zoomIdx > 0) scale(ZOOM_STEPS[zoomIdx - 1]);
                }}
              >
                −
              </button>
              <span className="studioMono">{Math.round(zoom * 100)}%</span>
              <button
                type="button"
                onClick={() => {
                  if (zoomIdx < ZOOM_STEPS.length - 1)
                    scale(ZOOM_STEPS[zoomIdx + 1]);
                }}
              >
                +
              </button>
            </div>
          </div>

          <div className="calmRollStripGroup">
            <span className="calmHarmonyChip" title={harmony.subline}>
              {harmony.chordShort}
            </span>
            <button
              type="button"
              className="calmRollCtrlBtn"
              disabled={!chosen}
              onClick={remove}
            >
              Xóa
            </button>
            <button
              type="button"
              className="calmRollCtrlBtn"
              disabled={!undo.length}
              onClick={() => travel(true)}
            >
              Hoàn tác
            </button>
            <button
              type="button"
              className="calmRollCtrlBtn"
              disabled={!redo.length}
              onClick={() => travel(false)}
            >
              Làm lại
            </button>
          </div>

          {/* Accessible hidden selects for Snap/Zoom/Loop range preservation */}
          <label className="srOnlyField">
            Snap
            <select value={snap} onChange={(e) => grid(+e.target.value)}>
              {[4, 8, 16, 32, 0].map((i) => (
                <option key={i} value={i}>
                  {i ? "1/" + i : "Tự do"}
                </option>
              ))}
            </select>
          </label>
          <label className="srOnlyField">
            Zoom
            <select value={zoom} onChange={(e) => scale(+e.target.value)}>
              {[1, 1.5, 2, 3].map((n) => (
                <option key={n} value={n}>
                  {n * 100}%
                </option>
              ))}
            </select>
          </label>
          <label className="srOnlyField">
            Lặp từ
            <select
              value={from}
              onChange={(e) => {
                start(+e.target.value);
                player.stop();
              }}
            >
              {[1, 2, 3, 4]
                .filter((i) => i <= to)
                .map((i) => (
                  <option key={i}>{i}</option>
                ))}
            </select>
          </label>
          <label className="srOnlyField">
            Đến
            <select
              value={to}
              onChange={(e) => {
                end(+e.target.value);
                player.stop();
              }}
            >
              {[1, 2, 3, 4]
                .filter((i) => i >= from)
                .map((i) => (
                  <option key={i}>{i}</option>
                ))}
            </select>
          </label>
        </div>

        {/* Maximized Piano Roll Note Grid */}
        <div className="scroll calmRollGridWrap" ref={scrollBoxRef}>
          <div className="keys calmRollKeys" style={{ width: width + KEY_W }}>
            <div className="beats calmRollRuler">
              {[1, 2, 3, 4].map((beatNum) => (
                <b key={beatNum} className="rulerBeatBlock">
                  <span className="rulerBarTag studioMono">
                    {beatNum === 1 ? "1.1" : `1.${beatNum}`}
                  </span>
                  <span className="rulerSubRow studioMono">
                    <span>.1</span>
                    <span>.2</span>
                    <span>.3</span>
                    <span>.4</span>
                  </span>
                </b>
              ))}
            </div>

            {Array.from({ length: 15 }, (_, i) => high - i).map((pitch) => {
              const black = isBlackKey(pitch);
              const isRootC = pitch % 12 === 0;
              const inScale = scaleMode !== "none" && scaleSet.has(pitch % 12);
              const sounding = soundingPitches.has(pitch);
              const hasPlacedNote = notePitchSet.has(pitch);
              return (
                <div
                  className={
                    "pitch" +
                    (black ? " blackRow" : " whiteRow") +
                    (isRootC ? " octaveRow" : "") +
                    (inScale ? " inScaleRow" : "")
                  }
                  key={pitch}
                >
                  <button
                    type="button"
                    className={
                      "key" +
                      (black ? " blackKey" : " whiteKey") +
                      (isRootC ? " rootC" : "") +
                      (hasPlacedNote ? " keyHasNote" : "") +
                      (sounding ? " soundingKey" : "")
                    }
                    title={`${name(pitch)} · MIDI ${pitch}`}
                    onClick={() =>
                      player.play(
                        {
                          ...score,
                          notes: [
                            {
                              pitch,
                              tick: 0,
                              length: ppq,
                              track: auditionVoice,
                              velocity: 100,
                            },
                          ],
                        },
                        name(pitch),
                        false,
                      )
                    }
                  >
                    {black && (
                      <span className="ebonyKeyCap" aria-hidden="true" />
                    )}
                    <span className="keyLabelText studioMono">
                      {name(pitch)}
                    </span>
                  </button>
                  <button
                    type="button"
                    className="strip"
                    aria-label={"Thêm MIDI " + pitch}
                    onClick={(e) => {
                      const dx = e.detail
                        ? e.clientX - e.currentTarget.getBoundingClientRect().left
                        : 0;
                      insert(
                        pitch,
                        clamp(
                          Math.floor(((dx / width) * total) / unit) * unit,
                          0,
                          total - 1,
                        ),
                      );
                    }}
                  />
                </div>
              );
            })}

            {(ghost || score).notes.map((n, i) => {
              if (n.pitch < low || n.pitch > high) return null;
              const role = !bass ? harmony.roles.get(n.pitch) : undefined;
              const isRootRole = role === "Gốc";
              return (
                <button
                  type="button"
                  className={
                    "note calmMidiNote" +
                    (isRootRole ? " rootNoteBar" : "") +
                    (soundingPitches.has(n.pitch) &&
                    playTick >= n.tick &&
                    playTick < n.tick + n.length
                      ? " noteSounding"
                      : "")
                  }
                  key={i}
                  aria-label={"Nốt " + n.pitch + " tick " + n.tick}
                  aria-pressed={ids.includes(i)}
                  style={{
                    left: KEY_W + (n.tick / total) * width,
                    width: Math.max(10, (n.length / total) * width),
                    top: RULER_H + (high - n.pitch) * ROW_H + 2,
                    height: ROW_H - 4,
                    opacity: 0.8 + (n.velocity / 127) * 0.2,
                  }}
                  onPointerDown={(e) => {
                    if (e.shiftKey || multi) return;
                    e.currentTarget.setPointerCapture(e.pointerId);
                    if (!ids.includes(i)) select([i]);
                    origin.current = {
                      x: e.clientX,
                      y: e.clientY,
                      index: i,
                      resize:
                        e.currentTarget.getBoundingClientRect().right -
                          e.clientX <
                        14,
                    };
                  }}
                  onPointerMove={(e) => {
                    const o = origin.current;
                    if (!o || o.index !== i) return;
                    drag(
                      shifted(
                        Math.round(
                          ((e.clientX - o.x) * total) / width / unit,
                        ) * unit,
                        Math.round((o.y - e.clientY) / ROW_H),
                        o.resize,
                      ),
                    );
                  }}
                  onPointerCancel={() => {
                    origin.current = null;
                    drag(undefined);
                  }}
                  onPointerUp={() => {
                    if (origin.current && ghost) commit(ghost);
                    origin.current = null;
                    drag(undefined);
                  }}
                  onClick={(e) => {
                    if (e.shiftKey || multi)
                      select(
                        ids.includes(i)
                          ? ids.filter((id) => id !== i)
                          : [...ids, i],
                      );
                    else if (!ids.includes(i)) select([i]);
                  }}
                >
                  <span className="studioMono">{name(n.pitch)}</span>
                  {role && <em className="noteRole">{role}</em>}
                </button>
              );
            })}

            {player.playing && (
              <i
                className="calmRollPlayhead"
                style={{ left: KEY_W + player.position * width }}
              />
            )}
          </div>

          {showVelocity && (
            <div
              className="calmVelocityLane"
              style={{ width: width + KEY_W }}
              aria-hidden="true"
            >
              <div className="velLabel">
                <span className="velVertTitle studioMono">VEL</span>
                <span className="velAxisMax studioMono">127</span>
                <span className="velAxisMin studioMono">0</span>
              </div>
              <div className="velTrack" style={{ width }}>
                {(ghost || score).notes.map((n, idx, arr) => {
                  const hPct = Math.max(
                    16,
                    Math.round((n.velocity / 127) * 82),
                  );
                  const sameTickOrder = arr
                    .slice(0, idx)
                    .filter((prev) => prev.tick === n.tick).length;
                  return (
                    <span
                      key={idx}
                      className={
                        "velStem" + (ids.includes(idx) ? " selected" : "")
                      }
                      style={{
                        left: `calc(${(n.tick / total) * 100}% + ${sameTickOrder * 26}px)`,
                        height: `${hPct}%`,
                      }}
                      onClick={() => select([idx])}
                    >
                      <em className="velCap" />
                      <b className="velValue studioMono">{n.velocity}</b>
                    </span>
                  );
                })}
              </div>
            </div>
          )}
        </div>

        {/* Compact Single-Row Inspector & Utility Footer */}
        <div className="calmRollFooterBar">
          <div className="calmRollInspectorInline">
            <label className="calmInlineControl">
              <span>Chọn nốt</span>
              <select
                value={chosen ? ids[0] : -1}
                onChange={(e) => select([+e.target.value])}
              >
                <option value={-1} disabled>
                  Chọn trên lưới
                </option>
                {notes.map((n, i) => (
                  <option key={i} value={i}>
                    {n.track} · {name(n.pitch)} · tick {n.tick}
                  </option>
                ))}
              </select>
            </label>

            {chosen && (
              <>
                {(
                  [
                    ["pitch", "MIDI", 0, 127],
                    ["tick", "Bắt đầu", 0, total - 1],
                    ["length", "Độ dài", 1, total - chosen.tick],
                    ["velocity", "Velocity", 1, 127],
                  ] as const
                ).map(([key, label, min, max]) => (
                  <label key={key} className="calmInlineControl">
                    <span>{label}</span>
                    <input
                      type="number"
                      key={ids[0] + "-" + chosen[key]}
                      min={min}
                      max={max}
                      defaultValue={chosen[key]}
                      onBlur={(e) =>
                        change({ [key]: clamp(+e.target.value, min, max) })
                      }
                      onKeyDown={(e) => {
                        if (e.key === "Enter") e.currentTarget.blur();
                      }}
                    />
                  </label>
                ))}
                <span className="calmRollPosBadge studioMono" aria-hidden="true">
                  {formatBarBeatTick(chosen.tick, ppq)}
                  {chosenRole
                    ? ` · ${INTERVAL_VERBOSE[chosenRole] || chosenRole}`
                    : ""}
                </span>
              </>
            )}
          </div>

          <div className="calmRollFooterActions">
            <button
              type="button"
              className={"calmRollCtrlBtn" + (showVelocity ? " isActive" : "")}
              aria-pressed={showVelocity}
              onClick={() => setShowVelocity((v) => !v)}
            >
              Velocity
            </button>
            <button
              type="button"
              className={"calmRollCtrlBtn" + (multi ? " isActive" : "")}
              aria-pressed={multi}
              onClick={() => toggle(!multi)}
            >
              Chọn nhiều
            </button>
            <button
              type="button"
              className="calmRollCtrlBtn"
              disabled={!chosen}
              onClick={copy}
            >
              Sao chép
            </button>
            <button
              type="button"
              className="calmRollCtrlBtn"
              onClick={() =>
                download("midi/export", score, "practice.mid").catch(() =>
                  warn("Không xuất được. Kiểm tra nốt trùng hoặc trống."),
                )
              }
            >
              Xuất MIDI
            </button>
            <label className="calmRollCtrlBtn calmMidiImportLabel">
              Nhập MIDI
              <input
                className="srOnlyField"
                type="file"
                accept=".mid,.midi"
                onChange={(e) => {
                  const file = e.target.files?.[0];
                  if (file) void importFile(file);
                  e.target.value = "";
                }}
              />
            </label>
            <button
              type="button"
              className="calmRollCtrlBtn"
              onClick={() => {
                if (confirm("Đặt lại nốt của bài?")) {
                  select([0]);
                  commit(initial);
                }
              }}
            >
              Đặt lại
            </button>
          </div>
        </div>

        {player.deviceError && <p role="alert">{player.deviceError}</p>}
        {error && <p role="alert">{error}</p>}
      </fieldset>
    </div>
  );
}
