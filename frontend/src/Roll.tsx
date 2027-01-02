import { useCallback, useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import { usePlayer } from "./audio";
import { basses, keyboards, voice } from "./voices10";
import { request } from "./http";
import type { Exercise, Note, Result, Score } from "./models";
import { TriadHeaderBar } from "./TriadHeaderBar";
import { TriadMidiPopover } from "./TriadMidiPopover";
import "./styles/roll-calm.css";
import "./styles/practice-triad-calm.css";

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

const SOLFEGE_SHORT: Record<number, string> = {
  0: "Đô",
  2: "Rê",
  4: "Mi",
  5: "Fa",
  7: "Sol",
  9: "La",
  11: "Si",
};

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
    <div className="calmRollWorkspace trdWorkstation">
      <TriadHeaderBar
        bass={bass}
        notes={draft.score.notes}
        ppq={draft.score.ppq}
        status={status}
        busy={busy}
        result={result}
        onRetrySave={() => void save(draft.score)}
        onSubmit={() => void submit()}
      />

      {result && (
        <section
          className={
            "calmRollResultBanner trdResultStrip" +
            (result.passed ? " isPass" : " isRetry")
          }
        >
          <div className="trdResultText">
            <strong>
              {result.passed ? "Đạt mục tiêu bài này" : "Cần thử lại"}
            </strong>
            <span>{result.message}</span>
            <small>
              Chỉ xét mẫu này. Nghe lại hai bản ở cùng tempo.
              {result.xp ? " · +" + result.xp + " XP" : ""}
            </small>
          </div>
          <Link className="trdPrimaryCta" to="/practice">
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
const KEY_W = 96;
const RULER_H = 30;
const ROW_COUNT = 15;

export function Piano({ score, target, initial, previous, save, busy }: Props) {
  const [ids, select] = useState<number[]>([0]);
  const [undo, past] = useState<Score[]>([]);
  const [redo, future] = useState<Score[]>([]);
  const [snap, grid] = useState(16);
  const [zoom, scale] = useState(1);
  const [click, metro] = useState(false);
  const [multi, toggle] = useState(false);
  const [from, start] = useState(1);
  const [to, end] = useState(4);
  const [loopOn, setLoopOn] = useState(true);
  const [scaleMode, setScaleMode] = useState<ScaleMode>("cmaj");
  const [showVelocity, setShowVelocity] = useState(true);
  const [midiPopOpen, setMidiPopOpen] = useState(false);
  const [auditionVoice, setAuditionVoice] = useState<AuditionTrack>(() =>
    initial.notes.some((n) => n.track === "Bass") ? "Bass" : "Piano",
  );
  const [error, warn] = useState("");
  const [soundingKeyList, setSoundingKeyList] = useState<number[]>([]);
  const [pressedKeyPitch, setPressedKeyPitch] = useState<number | null>(null);
  const [velDraft, setVelDraft] = useState<{ idx: number; val: number } | null>(
    null,
  );

  // Refs for zero-re-render 60fps Playhead + synchronized VEL scroll + dynamic row height
  const scrollBoxRef = useRef<HTMLDivElement>(null);
  const velScrollRef = useRef<HTMLDivElement>(null);
  const playheadRef = useRef<HTMLElement | null>(null);
  const lastSoundingKeySig = useRef("");
  const auditionCtxRef = useRef<AudioContext | null>(null);
  const glissandoActive = useRef(false);
  const lastGlissPitch = useRef<number | null>(null);
  const velPainting = useRef(false);
  const velScoreRef = useRef<Score | null>(null);

  const [baseGridWidth, setBaseGridWidth] = useState(1040);
  const [rowH, setRowH] = useState(34);

  const bass = initial.notes.find((n) => n.track === "Bass");
  const [ghost, drag] = useState<Score>();
  const origin = useRef<{
    x: number;
    y: number;
    index: number;
    resize: boolean;
  } | null>(null);

  const { ppq, notes } = score;
  const total = ppq * 4;
  const unit = snap ? total / snap : 1;
  const chosen = notes[ids[0]];
  const width = Math.round(baseGridWidth * zoom);
  const low = (bass || initial.notes[0]).pitch - 3;
  const high = low + (ROW_COUNT - 1);

  // Live score refs for 60fps onFrame callback without React state churn
  const liveScoreRef = useRef<Score>(score);
  const widthRef = useRef(width);
  widthRef.current = width;
  const totalRef = useRef(total);
  totalRef.current = total;
  const targetRef = useRef(target);
  targetRef.current = target;
  const prevRef = useRef(previous);
  prevRef.current = previous;
  const activeNotesRef = useRef(ghost || score);
  activeNotesRef.current = ghost || score;

  const onAudioFrame = useCallback((playName: string, normalized: number) => {
    const ph = playheadRef.current;
    if (ph) {
      ph.style.transform = `translate3d(${(normalized * widthRef.current).toFixed(1)}px, 0, 0)`;
    }
    const activeScore =
      playName === "Nghe mẫu"
        ? targetRef.current
        : playName === "Lần trước" && prevRef.current
          ? prevRef.current
          : activeNotesRef.current;
    liveScoreRef.current = activeScore;
    const t = normalized * totalRef.current;
    const pitches = activeScore.notes
      .filter((n) => t >= n.tick && t < n.tick + n.length)
      .map((n) => n.pitch);
    const sig = pitches.join(",");
    if (sig !== lastSoundingKeySig.current) {
      lastSoundingKeySig.current = sig;
      setSoundingKeyList(pitches);
    }
  }, []);

  const player = usePlayer(onAudioFrame);

  useEffect(() => {
    if (!player.playing && lastSoundingKeySig.current !== "") {
      lastSoundingKeySig.current = "";
      setSoundingKeyList([]);
    }
  }, [player.playing]);

  // Dynamic width & height ResizeObserver so rows fill 100vh with ZERO dead black void!
  useEffect(() => {
    const el = scrollBoxRef.current;
    if (!el) return;
    const measure = () => {
      const w = el.clientWidth;
      const h = el.clientHeight;
      if (w > 220) setBaseGridWidth(Math.max(560, w - KEY_W));
      if (h > 220) {
        const computed = Math.floor((h - RULER_H - 2) / ROW_COUNT);
        setRowH(Math.max(26, Math.min(44, computed)));
      }
    };
    measure();
    if (typeof ResizeObserver !== "undefined") {
      const ro = new ResizeObserver(measure);
      ro.observe(el);
      return () => ro.disconnect();
    }
  }, [showVelocity]);

  // Cleanup audition Web Audio context on unmount
  useEffect(() => {
    return () => {
      void auditionCtxRef.current?.close().catch(() => {});
      auditionCtxRef.current = null;
    };
  }, []);

  // Ultra-fast single-note audition (0-20ms) for piano keybed, glissando, and note insertion
  const previewPitch = useCallback(
    (pitch: number, velocity = 98) => {
      if (typeof AudioContext === "undefined") return;
      try {
        const ctx = (auditionCtxRef.current ??= new AudioContext());
        if (ctx.state === "suspended") void ctx.resume();
        const inst =
          auditionVoice === "Bass"
            ? basses["Finger Bass"]
            : keyboards["Grand Piano"];
        const size = Math.round(ctx.sampleRate * 0.42);
        const pcm = voice(inst, pitch, velocity, size, ctx.sampleRate);
        const buf = ctx.createBuffer(1, pcm.length, ctx.sampleRate);
        buf.getChannelData(0).set(pcm);
        const src = ctx.createBufferSource();
        src.buffer = buf;
        const g = ctx.createGain();
        g.gain.setValueAtTime(0.75, ctx.currentTime);
        src.connect(g);
        g.connect(ctx.destination);
        src.start();
      } catch {
        // Ignore restricted audio environments
      }
    },
    [auditionVoice],
  );

  // End keybed glissando cleanly on window pointerup
  useEffect(() => {
    const endGliss = () => {
      glissandoActive.current = false;
      lastGlissPitch.current = null;
      setPressedKeyPitch(null);
    };
    window.addEventListener("pointerup", endGliss);
    window.addEventListener("pointercancel", endGliss);
    return () => {
      window.removeEventListener("pointerup", endGliss);
      window.removeEventListener("pointercancel", endGliss);
    };
  }, []);

  const commit = useCallback(
    (next: Score, remember = true) => {
      if (busy || JSON.stringify(next) === JSON.stringify(score)) return;
      player.stop();
      warn("");
      if (remember) {
        past((u) => [...u.slice(-80), score]);
        future([]);
      }
      save(next);
    },
    [busy, player, save, score],
  );

  const travel = useCallback(
    (back: boolean) => {
      const stack = back ? undo : redo;
      if (!stack.length) return;
      past(back ? undo.slice(0, -1) : [...undo, score]);
      future(back ? [...redo, score] : redo.slice(0, -1));
      select([]);
      commit(stack[stack.length - 1], false);
    },
    [commit, redo, score, undo],
  );

  const change = useCallback(
    (patch: Partial<Note>) => {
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
    },
    [commit, ids, notes, score, total],
  );

  const insert = useCallback(
    (pitch: number, tick: number) => {
      if (notes.length >= 128 || busy) return;
      previewPitch(pitch, 96);
      const note: Note = {
        pitch,
        tick,
        length: Math.min(ppq * 2, total - tick),
        velocity: 96,
        track: initial.notes[0].track,
      };
      select([notes.length]);
      commit({ ...score, notes: [...notes, note] });
    },
    [busy, commit, initial.notes, notes, ppq, previewPitch, score, total],
  );

  const removeIndices = useCallback(
    (toRemove: number[]) => {
      if (!toRemove.length || busy) return;
      const removeSet = new Set(toRemove);
      commit({ ...score, notes: notes.filter((_, i) => !removeSet.has(i)) });
      select([]);
    },
    [busy, commit, notes, score],
  );

  const remove = useCallback(() => {
    removeIndices(ids);
  }, [ids, removeIndices]);

  const copy = useCallback(() => {
    const added = notes
      .filter((_, i) => ids.includes(i))
      .map((n) => ({ ...n, tick: clamp(n.tick + unit, 0, total - n.length) }));
    if (!added.length || notes.length + added.length > 128) return;
    select(added.map((_, i) => notes.length + i));
    commit({ ...score, notes: [...notes, ...added] });
  }, [commit, ids, notes, score, total, unit]);

  const shifted = useCallback(
    (dx: number, dy: number, resize = false) => ({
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
    }),
    [ids, notes, score, total],
  );

  const togglePlayMine = useCallback(() => {
    player.play(
      { ...score, bpm: score.bpm },
      "Bản của tôi",
      loopOn,
      [(from - 1) / 4, to / 4],
      click,
    );
  }, [click, from, loopOn, player, score, to]);

  // Global Piano Roll keyboard shortcuts (Space, Arrows, Del, Ctrl+Z, Ctrl+D, Esc)
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      const targetEl = e.target as HTMLElement | null;
      if (
        busy ||
        (targetEl &&
          (targetEl.tagName === "INPUT" ||
            targetEl.tagName === "TEXTAREA" ||
            targetEl.tagName === "SELECT" ||
            targetEl.isContentEditable))
      ) {
        return;
      }

      if (e.code === "Space") {
        e.preventDefault();
        togglePlayMine();
      } else if (e.key === "Escape") {
        origin.current = null;
        drag(undefined);
        select([]);
        setMidiPopOpen(false);
        player.stop();
      } else if (e.key === "Delete" || e.key === "Backspace") {
        if (ids.length) {
          e.preventDefault();
          remove();
        }
      } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") {
        e.preventDefault();
        travel(!e.shiftKey);
      } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "y") {
        e.preventDefault();
        travel(false);
      } else if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "d") {
        e.preventDefault();
        copy();
      } else if (e.key.startsWith("Arrow") && ids.length) {
        e.preventDefault();
        const next = shifted(
          e.key === "ArrowLeft" ? -unit : e.key === "ArrowRight" ? unit : 0,
          e.key === "ArrowUp" ? 1 : e.key === "ArrowDown" ? -1 : 0,
        );
        if (e.key === "ArrowUp" || e.key === "ArrowDown") {
          const moved = next.notes[ids[0]];
          if (moved) previewPitch(moved.pitch, moved.velocity);
        }
        commit(next);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [
    busy,
    commit,
    copy,
    ids,
    player,
    previewPitch,
    remove,
    shifted,
    togglePlayMine,
    travel,
    unit,
  ]);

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
      warn("Không đọc được MIDI. Kiểm tra định dạng và dung lượng tối đa 64 KiB.");
    }
  }

  // Velocity lane drag-to-paint helper
  function paintVelocityAt(clientX: number, clientY: number, trackEl: HTMLElement) {
    const rect = trackEl.getBoundingClientRect();
    const relY = Math.max(0, Math.min(1, 1 - (clientY - rect.top) / (rect.height || 1)));
    const nextVel = clamp(Math.round(relY * 126) + 1, 1, 127);
    const relX = Math.max(0, Math.min(1, (clientX - rect.left) / (rect.width || 1)));
    const base = velScoreRef.current || ghost || score;

    let bestIdx = ids[0] ?? -1;
    let bestDist = Infinity;
    base.notes.forEach((n, idx, arr) => {
      const sameTickOrder = arr
        .slice(0, idx)
        .filter((prev) => prev.tick === n.tick).length;
      const stemX = (n.tick / total) * rect.width + sameTickOrder * 26;
      const dist = Math.abs(stemX - relX * rect.width);
      if (dist < bestDist && dist < 34) {
        bestDist = dist;
        bestIdx = idx;
      }
    });

    if (bestIdx >= 0 && bestIdx < base.notes.length) {
      const updated: Score = {
        ...base,
        notes: base.notes.map((n, i) =>
          i === bestIdx ? { ...n, velocity: nextVel } : n,
        ),
      };
      velScoreRef.current = updated;
      drag(updated);
      select([bestIdx]);
      setVelDraft({ idx: bestIdx, val: nextVel });
    }
  }

  const displayScore = ghost || score;
  const harmony = analyzeHarmony(displayScore.notes, chosen?.tick ?? 0);
  const notePitchSet = new Set(displayScore.notes.map((n) => n.pitch));
  const scaleSet = SCALE_NOTES[scaleMode];
  const soundingSet = new Set(soundingKeyList);
  const zoomIdx = ZOOM_STEPS.indexOf(zoom as (typeof ZOOM_STEPS)[number]);
  const chosenRole =
    chosen && !bass ? harmony.roles.get(chosen.pitch) : undefined;
  const chosenOutOfScale =
    chosen && !bass && scaleMode !== "none" && !scaleSet.has(chosen.pitch % 12);

  // Check if complete C-Major triad target is satisfied (for subtle Emerald lock rim)
  const triadLockedComplete =
    !bass &&
    displayScore.notes.length === 3 &&
    [60, 64, 67].every((p) =>
      displayScore.notes.some(
        (n) =>
          n.pitch === p &&
          Math.abs(n.tick) <= Math.round(ppq * 0.08) &&
          Math.abs(n.length - ppq * 2) <= Math.round(ppq * 0.08),
      ),
    );

  const changedFromInitial =
    JSON.stringify(score.notes) !== JSON.stringify(initial.notes);

  function listen(label: string, s: Score, isMine = false) {
    const isPlayingThis = player.playing === label;
    return (
      <button
        type="button"
        className={
          (isMine ? "trdPlayMineBtn" : "trdQuietBtn") +
          (isPlayingThis ? " isPlaying" : "")
        }
        aria-pressed={isPlayingThis}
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
        {isPlayingThis ? (
          <span className="trdMiniEq" aria-hidden="true">
            <i />
            <i />
            <i />
          </span>
        ) : (
          <span aria-hidden="true">▶ </span>
        )}
        <span>{label}</span>
      </button>
    );
  }

  return (
    <div className="roll calmRollModule trdRollModule">
      <fieldset disabled={busy} className="calmRollFieldset trdFieldset">
        {/* 1. Single-Row Top Control Strip (48px, flex-shrink: 0) */}
        <div className="calmRollTopStrip trdTopStrip">
          <div className="calmRollStripGroup">
            {listen("Bản của tôi", score, true)}
            {listen("Nghe mẫu", target, false)}
            {previous && listen("Lần trước", previous, false)}
            <button
              type="button"
              className="trdQuietBtn"
              onClick={player.stop}
            >
              Dừng
            </button>
            <button
              type="button"
              className={"trdQuietBtn" + (loopOn ? " isActive" : "")}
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
              className={"trdQuietBtn" + (click ? " isActive" : "")}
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
            <label className="trdNumPill isBpm">
              <span>BPM</span>
              <input
                key={score.bpm}
                type="number"
                className="studioMono"
                defaultValue={score.bpm}
                min="40"
                max="240"
                onBlur={(e) =>
                  commit({ ...score, bpm: clamp(+e.target.value, 40, 240) })
                }
                onKeyDown={(e) => {
                  if (e.key === "Enter") e.currentTarget.blur();
                }}
              />
            </label>

            <label className="trdNumPill isScale">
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

            <div className="trdSnapSeg" role="group" aria-label="Grid Snap">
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
                  className={snap === val ? "isActive studioMono" : "studioMono"}
                  onClick={() => grid(Number(val))}
                >
                  {txt}
                </button>
              ))}
            </div>

            <label className="trdNumPill isVoice">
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

            <div className="trdZoomCompact" aria-hidden="true">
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
            <span
              className={`trdHarmonyChip studioMono${triadLockedComplete ? " isPass" : ""}`}
              title={harmony.subline}
            >
              {harmony.chordShort}
            </span>
            <button
              type="button"
              className="trdQuietBtn"
              disabled={!chosen}
              onClick={remove}
            >
              Xóa
            </button>
            <button
              type="button"
              className="trdQuietBtn"
              disabled={!undo.length}
              title="Hoàn tác [Ctrl+Z]"
              onClick={() => travel(true)}
            >
              Hoàn tác
            </button>
            {/* Single Làm lại button in top toolbar (eliminates duplicate Đặt lại at bottom) */}
            <button
              type="button"
              className="trdQuietBtn"
              disabled={!redo.length && !changedFromInitial}
              title={
                redo.length
                  ? "Làm lại bước vừa hoàn tác [Ctrl+Y]"
                  : "Đưa lưới về trạng thái ban đầu của bài"
              }
              onClick={() => {
                if (redo.length) {
                  travel(false);
                } else {
                  select([0]);
                  commit(initial);
                }
              }}
            >
              Làm lại
            </button>
          </div>

          {/* Accessible hidden selects preserving keyboard/test hooks */}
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

        {/* 2. Maximized Full-Height Piano Roll Grid (flex: 1; min-height: 0 — ZERO dead void!) */}
        <div
          className="scroll trdGridScroll"
          ref={scrollBoxRef}
          onScroll={(e) => {
            if (velScrollRef.current) {
              velScrollRef.current.scrollLeft = e.currentTarget.scrollLeft;
            }
          }}
        >
          <div className="keys trdKeysCanvas" style={{ width: width + KEY_W }}>
            <div className="beats trdRuler">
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

            {Array.from({ length: ROW_COUNT }, (_, i) => high - i).map(
              (pitch) => {
                const black = isBlackKey(pitch);
                const isRootC = pitch % 12 === 0;
                const inScale =
                  scaleMode !== "none" && scaleSet.has(pitch % 12);
                const sounding =
                  soundingSet.has(pitch) || pressedKeyPitch === pitch;
                const hasPlacedNote = notePitchSet.has(pitch);
                const solfege = !black ? SOLFEGE_SHORT[pitch % 12] : undefined;
                return (
                  <div
                    className={
                      "pitch" +
                      (black ? " blackRow" : " whiteRow") +
                      (isRootC ? " octaveRow" : "") +
                      (inScale ? " inScaleRow" : "")
                    }
                    style={{ height: rowH }}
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
                      title={`${name(pitch)}${solfege ? " · " + solfege : ""} · MIDI ${pitch}`}
                      onPointerDown={() => {
                        glissandoActive.current = true;
                        lastGlissPitch.current = pitch;
                        setPressedKeyPitch(pitch);
                        previewPitch(pitch, 102);
                      }}
                      onPointerEnter={() => {
                        if (
                          glissandoActive.current &&
                          lastGlissPitch.current !== pitch
                        ) {
                          lastGlissPitch.current = pitch;
                          setPressedKeyPitch(pitch);
                          previewPitch(pitch, 96);
                        }
                      }}
                    >
                      {black && (
                        <span className="ebonyKeyCap" aria-hidden="true" />
                      )}
                      <span className="keyLabelText studioMono">
                        {name(pitch)}
                        {solfege && (
                          <em className="keySolfege">· {solfege}</em>
                        )}
                      </span>
                    </button>

                    <button
                      type="button"
                      className="strip"
                      aria-label={"Thêm MIDI " + pitch}
                      onClick={(e) => {
                        const dx = e.detail
                          ? e.clientX -
                            e.currentTarget.getBoundingClientRect().left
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
              },
            )}

            {/* MIDI Notes (In-scale Champagne / Complete Lock Emerald / Out-of-scale Soft Coral!) */}
            {displayScore.notes.map((n, i) => {
              if (n.pitch < low || n.pitch > high) return null;
              const role = !bass ? harmony.roles.get(n.pitch) : undefined;
              const isRootRole = role === "Gốc";
              const outOfScale =
                !bass &&
                scaleMode !== "none" &&
                !scaleSet.has(n.pitch % 12);
              const noteSounding = soundingSet.has(n.pitch);

              return (
                <button
                  type="button"
                  className={
                    "note trdMidiNote" +
                    (isRootRole ? " isRootNote" : "") +
                    (outOfScale ? " isOutOfScale" : "") +
                    (triadLockedComplete && !outOfScale
                      ? " isTriadComplete"
                      : "") +
                    (noteSounding ? " isSounding" : "")
                  }
                  key={i}
                  aria-label={"Nốt " + n.pitch + " tick " + n.tick}
                  aria-pressed={ids.includes(i)}
                  title={`${name(n.pitch)} (MIDI ${n.pitch}) · ${(n.length / ppq).toFixed(2)} phách (${n.length}t) · Click phải để xóa`}
                  style={{
                    left: KEY_W + (n.tick / total) * width,
                    width: Math.max(14, (n.length / total) * width),
                    top: RULER_H + (high - n.pitch) * rowH + 3,
                    height: Math.max(18, rowH - 6),
                    opacity: 0.84 + (n.velocity / 127) * 0.16,
                  }}
                  onContextMenu={(e) => {
                    e.preventDefault();
                    removeIndices([i]);
                  }}
                  onPointerDown={(e) => {
                    if (e.button === 2 || e.shiftKey || multi) return;
                    e.currentTarget.setPointerCapture(e.pointerId);
                    if (!ids.includes(i)) select([i]);
                    previewPitch(n.pitch, n.velocity);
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
                        Math.round((o.y - e.clientY) / rowH),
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
                  <span className="trdNoteName studioMono">
                    {name(n.pitch)}
                    {!isBlackKey(n.pitch) && SOLFEGE_SHORT[n.pitch % 12]
                      ? ` · ${SOLFEGE_SHORT[n.pitch % 12]}`
                      : ""}
                  </span>
                  {outOfScale ? (
                    <em className="trdNoteTag isAlert">
                      {role ? `${role} · Ngoài scale` : "Ngoài scale"}
                    </em>
                  ) : (
                    role && <em className="trdNoteTag">{role}</em>
                  )}
                  <span className="trdResizeGrip" aria-hidden="true" />
                </button>
              );
            })}

            {/* 60fps GPU-Transformed Playhead (Zero React re-render per frame!) */}
            {player.playing && (
              <i
                ref={playheadRef}
                className="trdPlayhead"
                style={{ left: KEY_W }}
              />
            )}
          </div>
        </div>

        {/* 3. Docked Velocity Lane (82px, flex-shrink: 0 — directly hugging the bottom footer!) */}
        {showVelocity && (
          <div className="trdVelocityLane" aria-hidden="true">
            <div className="velLabel">
              <span className="velVertTitle studioMono">VEL</span>
              <span className="velAxisMax studioMono">
                {velDraft ? velDraft.val : 127}
              </span>
              <span className="velAxisMin studioMono">0</span>
            </div>
            <div className="trdVelViewport" ref={velScrollRef}>
              <div
                className="velTrack"
                style={{ width }}
                onPointerDown={(e) => {
                  velPainting.current = true;
                  velScoreRef.current = displayScore;
                  e.currentTarget.setPointerCapture(e.pointerId);
                  paintVelocityAt(e.clientX, e.clientY, e.currentTarget);
                }}
                onPointerMove={(e) => {
                  if (!velPainting.current) return;
                  paintVelocityAt(e.clientX, e.clientY, e.currentTarget);
                }}
                onPointerUp={(e) => {
                  if (!velPainting.current) return;
                  velPainting.current = false;
                  if (e.currentTarget.hasPointerCapture(e.pointerId)) {
                    e.currentTarget.releasePointerCapture(e.pointerId);
                  }
                  const finalScore = velScoreRef.current;
                  velScoreRef.current = null;
                  setVelDraft(null);
                  drag(undefined);
                  if (finalScore) commit(finalScore);
                }}
                onPointerCancel={() => {
                  velPainting.current = false;
                  velScoreRef.current = null;
                  setVelDraft(null);
                  drag(undefined);
                }}
              >
                {displayScore.notes.map((n, idx, arr) => {
                  const hPct = Math.max(
                    16,
                    Math.round((n.velocity / 127) * 78),
                  );
                  const sameTickOrder = arr
                    .slice(0, idx)
                    .filter((prev) => prev.tick === n.tick).length;
                  const outOfScale =
                    !bass &&
                    scaleMode !== "none" &&
                    !scaleSet.has(n.pitch % 12);
                  return (
                    <span
                      key={idx}
                      className={
                        "velStem" +
                        (ids.includes(idx) ? " selected" : "") +
                        (outOfScale ? " isOutOfScale" : "")
                      }
                      style={{
                        left: `calc(${(n.tick / total) * 100}% + ${sameTickOrder * 26}px)`,
                        height: `${hPct}%`,
                      }}
                    >
                      <em className="velCap" />
                      <b className="velValue studioMono">{n.velocity}</b>
                    </span>
                  );
                })}
              </div>
            </div>
          </div>
        )}

        {/* 4. Clean Spacious Bottom Inspector & Utility Footer (flex-shrink: 0) */}
        <div className="trdFooterBar">
          <div className="trdInspectorRow">
            <label className="trdNumPill isNoteSelect">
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
                <label className="trdNumPill isMidi">
                  <span>MIDI</span>
                  <input
                    type="number"
                    className="studioMono"
                    key={ids[0] + "-p-" + chosen.pitch}
                    min={0}
                    max={127}
                    defaultValue={chosen.pitch}
                    onBlur={(e) =>
                      change({ pitch: clamp(+e.target.value, 0, 127) })
                    }
                    onKeyDown={(e) => {
                      if (e.key === "Enter") e.currentTarget.blur();
                    }}
                  />
                </label>

                <label
                  className="trdNumPill isTick"
                  title={`Vị trí bắt đầu: ${formatBarBeatTick(chosen.tick, ppq)} (${chosen.tick} ticks)`}
                >
                  <span>Bắt đầu</span>
                  <input
                    type="number"
                    className="studioMono"
                    key={ids[0] + "-t-" + chosen.tick}
                    min={0}
                    max={total - 1}
                    defaultValue={chosen.tick}
                    onBlur={(e) =>
                      change({ tick: clamp(+e.target.value, 0, total - 1) })
                    }
                    onKeyDown={(e) => {
                      if (e.key === "Enter") e.currentTarget.blur();
                    }}
                  />
                </label>

                {/* Friendly Beat Duration on Triad (2.0 phách + tick tooltip) & exact tick input on Bass */}
                {!bass ? (
                  <label
                    className="trdNumPill isBeatLen"
                    title={`${chosen.length} ticks (${(chosen.length / ppq).toFixed(2)} phách · 1 phách = ${ppq}t)`}
                  >
                    <span>Độ dài</span>
                    <input
                      type="number"
                      className="studioMono"
                      key={ids[0] + "-lb-" + chosen.length}
                      min={0.25}
                      max={4}
                      step={0.25}
                      defaultValue={Number((chosen.length / ppq).toFixed(2))}
                      onBlur={(e) => {
                        const raw = Number(e.target.value);
                        if (!Number.isFinite(raw) || raw <= 0) return;
                        const nextTicks =
                          raw > 16 ? raw : Math.round(raw * ppq);
                        change({
                          length: clamp(nextTicks, 1, total - chosen.tick),
                        });
                      }}
                      onKeyDown={(e) => {
                        if (e.key === "Enter") e.currentTarget.blur();
                      }}
                    />
                    <small className="trdUnitTag">phách</small>
                  </label>
                ) : (
                  <label
                    className="trdNumPill isTick"
                    title={`${(chosen.length / ppq).toFixed(2)} phách`}
                  >
                    <span>Độ dài</span>
                    <input
                      type="number"
                      className="studioMono"
                      key={ids[0] + "-lt-" + chosen.length}
                      min={1}
                      max={total - chosen.tick}
                      defaultValue={chosen.length}
                      onBlur={(e) =>
                        change({
                          length: clamp(
                            +e.target.value,
                            1,
                            total - chosen.tick,
                          ),
                        })
                      }
                      onKeyDown={(e) => {
                        if (e.key === "Enter") e.currentTarget.blur();
                      }}
                    />
                  </label>
                )}

                <label className="trdNumPill isVel">
                  <span>Velocity</span>
                  <input
                    type="number"
                    className="studioMono"
                    key={ids[0] + "-v-" + chosen.velocity}
                    min={1}
                    max={127}
                    defaultValue={chosen.velocity}
                    onBlur={(e) =>
                      change({ velocity: clamp(+e.target.value, 1, 127) })
                    }
                    onKeyDown={(e) => {
                      if (e.key === "Enter") e.currentTarget.blur();
                    }}
                  />
                </label>

                <span
                  className={`trdPosBadge studioMono${chosenOutOfScale ? " isAlert" : ""}`}
                  aria-hidden="true"
                >
                  {formatBarBeatTick(chosen.tick, ppq)}
                  {chosenOutOfScale
                    ? " · Ngoài scale"
                    : chosenRole
                      ? ` · ${INTERVAL_VERBOSE[chosenRole] || chosenRole}`
                      : ""}
                </span>
              </>
            )}
          </div>

          <div className="trdFooterActions">
            <button
              type="button"
              className={"trdQuietBtn" + (showVelocity ? " isActive" : "")}
              aria-pressed={showVelocity}
              onClick={() => setShowVelocity((v) => !v)}
            >
              Velocity
            </button>
            <button
              type="button"
              className={"trdQuietBtn" + (multi ? " isActive" : "")}
              aria-pressed={multi}
              onClick={() => toggle(!multi)}
            >
              Chọn nhiều
            </button>
            <button
              type="button"
              className="trdQuietBtn"
              disabled={!chosen}
              title="Nhân bản nốt đang chọn [Ctrl+D]"
              onClick={copy}
            >
              Sao chép
            </button>
            <TriadMidiPopover
              open={midiPopOpen}
              onToggle={() => setMidiPopOpen((v) => !v)}
              onClose={() => setMidiPopOpen(false)}
              onExportMidi={() =>
                void download("midi/export", score, "practice.mid").catch(() =>
                  warn("Không xuất được. Kiểm tra nốt trùng hoặc trống."),
                )
              }
              onImportMidi={(file) => void importFile(file)}
            />
          </div>
        </div>

        {player.deviceError && (
          <p className="trdAlertLine" role="alert">
            {player.deviceError}
          </p>
        )}
        {error && (
          <p className="trdAlertLine" role="alert">
            {error}
          </p>
        )}
      </fieldset>
    </div>
  );
}
