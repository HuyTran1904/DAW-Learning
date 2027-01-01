import { useCallback, useEffect, useRef, useState } from "react";
import { usePlayer } from "./audio";
import { drum } from "./drums10";
import { ClapCheck, inCheck } from "./ClapCheck";
import { ClapHeaderBar } from "./ClapHeaderBar";
import { ClapSequencerStage } from "./ClapSequencerStage";
import { ClapResultDock } from "./ClapResultDock";
import { ClapFlGuideCard } from "./ClapFlGuideCard";
import type { Library, Score } from "./models";
import type { Store } from "./score";
import "./styles/practice-clap-calm.css";

function moveClapNote(score: Score, noteIndex: number, tick: number): Score {
  return {
    ...score,
    notes: score.notes.map((n, j) => (j === noteIndex ? { ...n, tick } : n)),
  };
}

export function ClapWorkspace({
  data,
  store,
  refresh,
}: {
  data: Library;
  store: Store;
  refresh: () => void;
}) {
  const { play, playing, stop, position, deviceError } = usePlayer();
  const [draft, setDraft] = useState(data.draft);
  const [status, setStatus] = useState("");
  const [result, setResult] = useState(data.results[0]);
  const [busy, setBusy] = useState(false);
  const [checking, setChecking] = useState(
    () =>
      new URLSearchParams(location.search).get("mode") === "listen" ||
      inCheck(),
  );
  const [earCheck, setEarCheck] = useState(false);
  const [countBeats, setCountBeats] = useState(true);

  const [history, setHistory] = useState<number[]>([]);
  const [future, setFuture] = useState<number[]>([]);
  const [drag, setDrag] = useState<number>();
  const attempt = useRef("");
  const previewCtx = useRef<AudioContext | null>(null);

  const { score } = draft;
  const clap2Index = score.notes.map((n) => n.track).lastIndexOf("Clap");
  const stepSize = score.ppq / 4;
  const current = Math.round(score.notes[clap2Index].tick / stepSize);
  const previous = data.results[draft.step === 4 ? 1 : 0];
  const playheadStep = playing ? Math.min(15, Math.floor(position * 16)) : -1;

  // Cleanup one-shot preview context cleanly on unmount
  useEffect(() => {
    return () => {
      void previewCtx.current?.close().catch(() => {});
      previewCtx.current = null;
    };
  }, []);

  const previewPad = useCallback((track: "Kick" | "Clap") => {
    if (typeof AudioContext === "undefined") return;
    try {
      const ctx = (previewCtx.current ??= new AudioContext());
      if (ctx.state === "suspended") void ctx.resume();
      const samples = drum(track === "Kick" ? 0 : 2, ctx.sampleRate, undefined, 0.85);
      const buf = ctx.createBuffer(1, samples.length, ctx.sampleRate);
      buf.getChannelData(0).set(samples);
      const src = ctx.createBufferSource();
      src.buffer = buf;
      src.connect(ctx.destination);
      src.start();
    } catch {
      // Ignore audio preview errors in restricted environments
    }
  }, []);

  const save = useCallback(
    async (next: Score, phase: number, keepPlaying = false) => {
      if (busy) return;
      if (!keepPlaying) stop();
      attempt.current = "";
      const d = { ...draft, score: next, step: phase };
      setDraft(d);
      setBusy(true);
      setStatus("Đang lưu…");
      try {
        setDraft(await store.save(d));
        setStatus("Đã lưu nháp");
        refresh();
      } catch (e) {
        setStatus(
          e instanceof Error && e.message === "conflict"
            ? "Xung đột bản nháp"
            : "Chưa lưu",
        );
      } finally {
        setBusy(false);
      }
    },
    [busy, draft, refresh, stop, store],
  );

  const shift = useCallback(
    (i: number) => {
      if (i >= 0 && i <= 15 && i !== current && !busy) {
        setHistory((h) => [...h.slice(-99), current]);
        setFuture([]);
        void save(moveClapNote(score, clap2Index, i * stepSize), 1);
      }
    },
    [busy, clap2Index, current, save, score, stepSize],
  );

  const travel = useCallback(
    (back: boolean) => {
      const stack = back ? history : future;
      if (!stack.length || busy) return;
      setHistory(back ? history.slice(0, -1) : [...history, current]);
      setFuture(back ? [...future, current] : future.slice(0, -1));
      void save(
        moveClapNote(score, clap2Index, stack[stack.length - 1] * stepSize),
        1,
      );
    },
    [busy, clap2Index, current, future, history, save, score, stepSize],
  );

  const submit = useCallback(async () => {
    stop();
    setBusy(true);
    try {
      attempt.current ||= crypto.randomUUID();
      const r = await store.submit(attempt.current, draft);
      setResult(r);
      setDraft({ ...draft, step: 4, revision: r.revision });
      refresh();
      setStatus("Đã lưu kết quả");
      requestAnimationFrame(() =>
        document.querySelector<HTMLElement>(".clapFeedback")?.focus(),
      );
    } catch (e) {
      setStatus(
        e instanceof Error && e.message === "conflict"
          ? "Xung đột bản nháp"
          : "Lỗi nộp bài · Thử lại",
      );
    } finally {
      setBusy(false);
    }
  }, [draft, refresh, stop, store]);

  const playMine = useCallback(() => {
    play(score, "Bản của tôi", true, undefined, countBeats);
    if (draft.step === 1 && status === "Đã lưu nháp") {
      void save(score, 2, true);
    }
  }, [countBeats, draft.step, play, save, score, status]);

  const playTarget = useCallback(() => {
    play(data.target, "Nghe mẫu", true, undefined, countBeats);
  }, [countBeats, data.target, play]);

  const playPrevious = useCallback(() => {
    if (!previous) return;
    play(previous.score, "Lần trước", true, undefined, countBeats);
  }, [countBeats, play, previous]);

  // Studio keyboard shortcuts (skipped strictly inside <input>/<textarea>/<select>)
  useEffect(() => {
    if (checking) return;
    const onKeyDown = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      if (
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.tagName === "SELECT" ||
          target.isContentEditable)
      ) {
        return;
      }

      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "z") {
        e.preventDefault();
        if (e.shiftKey) travel(false);
        else travel(true);
        return;
      }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "y") {
        e.preventDefault();
        travel(false);
        return;
      }
      if (e.ctrlKey || e.metaKey || e.altKey) return;

      if (e.code === "Space") {
        e.preventDefault();
        playMine();
      } else if (e.key.toLowerCase() === "m") {
        e.preventDefault();
        playTarget();
      } else if (e.key.toLowerCase() === "e") {
        e.preventDefault();
        setEarCheck((v) => !v);
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        shift(current - 1);
      } else if (e.key === "ArrowRight") {
        e.preventDefault();
        shift(current + 1);
      }
    };
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [checking, current, playMine, playTarget, shift, travel]);

  if (checking) {
    return <ClapCheck score={score} finish={() => setChecking(false)} />;
  }

  const canSubmit =
    !busy && status !== "Chưa lưu" && status !== "Xung đột bản nháp";

  return (
    <div className="calmClapWorkstation">
      {/* 1. Compact Lesson Header Bar (54px) */}
      <ClapHeaderBar
        currentStep={draft.step}
        bpm={score.bpm}
        earCheck={earCheck}
        onToggleEarCheck={() => setEarCheck((v) => !v)}
      />

      {/* 2. Locked 100vh 2-Column Split Workspace (1fr Sequencer + 360px Right Dock) */}
      <div className="clpMainGrid">
        <ClapSequencerStage
          score={score}
          targetScore={data.target}
          previousScore={previous?.score}
          current={current}
          drag={drag}
          playing={playing}
          playheadStep={playheadStep}
          countBeats={countBeats}
          earCheck={earCheck}
          busy={busy}
          status={status}
          deviceError={deviceError}
          canUndo={history.length > 0}
          canRedo={future.length > 0}
          canSubmit={canSubmit}
          stepSize={stepSize}
          clap2Index={clap2Index}
          onPlayMine={playMine}
          onPlayTarget={playTarget}
          onPlayPrevious={playPrevious}
          onToggleCountBeats={() => setCountBeats((v) => !v)}
          onShift={shift}
          onPreviewPad={previewPad}
          onDragPreview={setDrag}
          onUndo={() => travel(true)}
          onRedo={() => travel(false)}
          onResetDraft={() => {
            setHistory([]);
            setFuture([]);
            void save(moveClapNote(score, clap2Index, 7800), 0);
          }}
          onRetrySave={() => void save(score, draft.step)}
          onReloadPage={() => location.reload()}
          onSubmit={() => void submit()}
        />

        <aside className="clpRightDock" aria-label="Kết quả và hướng dẫn FL Studio">
          <ClapResultDock
            draftStep={draft.step}
            current={current}
            score={score}
            result={result}
            previous={previous}
            lessons={data.lessons}
            earCheck={earCheck}
            busy={busy}
            onEditAgain={() => void save(score, 3)}
          />
          <ClapFlGuideCard />
        </aside>
      </div>
    </div>
  );
}
