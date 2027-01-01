import { useCallback, useEffect, useRef, useState } from "react";
import { Play } from "lucide-react";

const INTERVALS = [
  { key: "1", label: "2 thứ (1st)", semitones: 1, note: "C♯4" },
  { key: "2", label: "2 trưởng (2st)", semitones: 2, note: "D4" },
  { key: "3", label: "3 thứ (3st)", semitones: 3, note: "D♯4" },
  { key: "4", label: "3 trưởng (4st)", semitones: 4, note: "E4" },
  { key: "5", label: "4 đúng (5st)", semitones: 5, note: "F4" },
  { key: "6", label: "5 đúng (7st)", semitones: 7, note: "G4" },
  { key: "7", label: "6 trưởng (9st)", semitones: 9, note: "A4" },
  { key: "8", label: "8 đúng (12st)", semitones: 12, note: "C5" },
] as const;

const QUESTION_POOL = [7, 4, 5, 3, 2, 9, 12, 1];

const OCTAVE_WHITE = [
  { midi: 60, name: "C4" },
  { midi: 62, name: "D4" },
  { midi: 64, name: "E4" },
  { midi: 65, name: "F4" },
  { midi: 67, name: "G4" },
  { midi: 69, name: "A4" },
  { midi: 71, name: "B4" },
  { midi: 72, name: "C5" },
] as const;

const OCTAVE_BLACK = [
  { midi: 61, leftPct: 9.2 },
  { midi: 63, leftPct: 21.8 },
  { midi: 66, leftPct: 46.8 },
  { midi: 68, leftPct: 59.3 },
  { midi: 70, leftPct: 71.8 },
] as const;

function midiToHz(midi: number) {
  return 440 * Math.pow(2, (midi - 69) / 12);
}

export type EarTelemetry = {
  mode: string;
  questionNum: number;
  totalQuestions: number;
  correct: number;
  answered: number;
};

export function PracticeEarTab({
  onTelemetry,
  playRootRef,
}: {
  onTelemetry: (t: EarTelemetry) => void;
  playRootRef: React.MutableRefObject<(() => void) | null>;
}) {
  const [subMode, setSubMode] = useState<"Quãng" | "Âm giai" | "Cao độ">("Quãng");
  const [difficulty, setDifficulty] = useState<"Cơ bản" | "Trung cấp" | "Nâng cao">("Cơ bản");
  const [harmonic, setHarmonic] = useState(false);
  const [qIndex, setQIndex] = useState(0);
  const [picked, setPicked] = useState<number | null>(null);
  const [shakeWrong, setShakeWrong] = useState(false);
  const [correctCount, setCorrectCount] = useState(0);
  const [answeredCount, setAnsweredCount] = useState(0);
  const [soundingMidi, setSoundingMidi] = useState<number | null>(null);
  const [isPlaying, setIsPlaying] = useState(false);

  const canvasRef = useRef<HTMLCanvasElement>(null);
  const ctxRef = useRef<AudioContext | null>(null);

  const targetSemis = QUESTION_POOL[qIndex % QUESTION_POOL.length];
  const targetMidi = 60 + targetSemis;
  const targetMeta = INTERVALS.find((x) => x.semitones === targetSemis)!;
  const isRevealed = picked !== null;
  const isCorrect = picked === targetSemis;

  useEffect(() => {
    onTelemetry({
      mode: subMode,
      questionNum: (qIndex % 8) + 1,
      totalQuestions: 8,
      correct: correctCount,
      answered: answeredCount,
    });
  }, [subMode, qIndex, correctCount, answeredCount, onTelemetry]);

  const ensureCtx = useCallback(() => {
    if (typeof AudioContext === "undefined") return null;
    if (!ctxRef.current || ctxRef.current.state === "closed") {
      ctxRef.current = new AudioContext();
    }
    if (ctxRef.current.state === "suspended") {
      void ctxRef.current.resume();
    }
    return ctxRef.current;
  }, []);

  useEffect(
    () => () => {
      if (ctxRef.current) {
        void ctxRef.current.close().catch(() => {});
        ctxRef.current = null;
      }
    },
    [],
  );

  const playNote = useCallback(
    (midi: number, delay = 0, duration = 0.65) => {
      const ctx = ensureCtx();
      if (!ctx) return;
      const now = ctx.currentTime + delay;
      const osc = ctx.createOscillator();
      const osc2 = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "triangle";
      osc2.type = "sine";
      const hz = midiToHz(midi);
      osc.frequency.setValueAtTime(hz, now);
      osc2.frequency.setValueAtTime(hz * 2, now);
      const overtoneGain = ctx.createGain();
      overtoneGain.gain.setValueAtTime(0.14, now);
      gain.gain.setValueAtTime(0.0001, now);
      gain.gain.linearRampToValueAtTime(0.22, now + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0008, now + duration);
      osc.connect(gain);
      osc2.connect(overtoneGain);
      overtoneGain.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now);
      osc2.start(now);
      osc.stop(now + duration + 0.04);
      osc2.stop(now + duration + 0.04);
      window.setTimeout(() => setSoundingMidi(midi), Math.round(delay * 1000));
      window.setTimeout(
        () => setSoundingMidi((cur) => (cur === midi ? null : cur)),
        Math.round((delay + duration * 0.8) * 1000),
      );
    },
    [ensureCtx],
  );

  const playQuestion = useCallback(
    (forceSequential = false) => {
      setIsPlaying(true);
      const playBoth = harmonic && !forceSequential;
      playNote(60, 0.02, 0.72);
      playNote(targetMidi, playBoth ? 0.02 : 0.46, 0.78);
      window.setTimeout(() => setIsPlaying(false), playBoth ? 780 : 1240);
    },
    [harmonic, playNote, targetMidi],
  );

  const playRootC4 = useCallback(() => {
    setIsPlaying(true);
    playNote(60, 0.02, 0.7);
    window.setTimeout(() => setIsPlaying(false), 720);
  }, [playNote]);

  playRootRef.current = playRootC4;

  const chooseAnswer = useCallback(
    (semis: number) => {
      if (picked !== null) return;
      setPicked(semis);
      setAnsweredCount((c) => c + 1);
      if (semis === targetSemis) {
        setCorrectCount((c) => c + 1);
      } else {
        setShakeWrong(true);
        window.setTimeout(() => setShakeWrong(false), 220);
      }
      playNote(60, 0.02, 0.55);
      playNote(targetMidi, 0.34, 0.65);
    },
    [picked, targetSemis, targetMidi, playNote],
  );

  const nextQuestion = useCallback(() => {
    setPicked(null);
    setQIndex((i) => (i + 1) % QUESTION_POOL.length);
  }, []);

  // Keyboard shortcuts: Space, R, G, 1-8, Enter
  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (document.querySelector("dialog[open]")) return;
      if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
      const el = e.target as HTMLElement | null;
      if (el && el.matches("input,textarea,select,[contenteditable]")) return;
      if (e.code === "Space") {
        e.preventDefault();
        playQuestion(false);
        return;
      }
      const lower = e.key.toLowerCase();
      if (lower === "r") {
        e.preventDefault();
        playQuestion(true);
        return;
      }
      if (lower === "g") {
        e.preventDefault();
        playRootC4();
        return;
      }
      if (e.key === "Enter" && picked !== null) {
        e.preventDefault();
        nextQuestion();
        return;
      }
      const match = INTERVALS.find((item) => item.key === e.key);
      if (match) {
        e.preventDefault();
        chooseAnswer(match.semitones);
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [playQuestion, playRootC4, chooseAnswer, nextQuestion, picked]);

  // 60fps Interval Contour Canvas
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    let raf = 0;
    let phase = 0;

    const render = () => {
      const dpr = window.devicePixelRatio || 1;
      const rect = canvas.getBoundingClientRect();
      const w = Math.max(300, Math.round(rect.width));
      const h = Math.max(150, Math.round(rect.height));
      if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
        canvas.width = w * dpr;
        canvas.height = h * dpr;
      }
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, w, h);

      // Subtle horizontal pitch grid
      ctx.strokeStyle = "rgba(255, 255, 255, 0.045)";
      ctx.lineWidth = 1;
      for (let i = 1; i <= 4; i++) {
        const y = (h / 5) * i;
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(w, y);
        ctx.stroke();
      }

      // Gentle ambient carrier sine wave
      const amp = isPlaying ? 9 : 4.5;
      ctx.beginPath();
      ctx.strokeStyle = "rgba(56, 189, 248, 0.25)";
      ctx.lineWidth = 1.2;
      for (let x = 0; x <= w; x += 4) {
        const y = h * 0.5 + Math.sin((x / w) * Math.PI * 5 + phase) * amp;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // Origin (C4) and Target coordinates
      const x1 = w * 0.24;
      const y1 = h * 0.68;
      const x2 = w * 0.74;
      const normRise = isRevealed ? targetSemis / 12 : 0.58;
      const y2 = h * (0.68 - normRise * 0.44);

      // Dashed Champagne contour arc
      ctx.save();
      ctx.beginPath();
      ctx.setLineDash([4, 4]);
      ctx.strokeStyle = isRevealed
        ? isCorrect
          ? "#34d399"
          : "#f87171"
        : "rgba(229, 193, 122, 0.68)";
      ctx.lineWidth = 1.6;
      ctx.moveTo(x1, y1);
      ctx.quadraticCurveTo((x1 + x2) / 2, Math.min(y1, y2) - 24, x2, y2);
      ctx.stroke();
      ctx.restore();

      // Origin node (Cyan)
      ctx.beginPath();
      ctx.arc(x1, y1, 5, 0, Math.PI * 2);
      ctx.fillStyle = "#38bdf8";
      ctx.fill();
      ctx.font = '600 11px "JetBrains Mono", monospace';
      ctx.fillStyle = "#f3f5f8";
      ctx.textAlign = "center";
      ctx.fillText("C4 (Gốc)", x1, y1 + 19);

      // Target node (Champagne / Emerald / Soft Red)
      ctx.beginPath();
      ctx.arc(x2, y2, 5, 0, Math.PI * 2);
      ctx.fillStyle = isRevealed
        ? isCorrect
          ? "#34d399"
          : "#f87171"
        : "#e5c17a";
      ctx.fill();
      ctx.fillStyle = "#f3f5f8";
      ctx.fillText(
        isRevealed
          ? `${targetMeta.note} (+${targetSemis}st)`
          : "? (Đích)",
        x2,
        y2 + 19,
      );

      if (isPlaying) {
        phase += 0.08;
        raf = requestAnimationFrame(render);
      }
    };
    render();
    return () => cancelAnimationFrame(raf);
  }, [isPlaying, isRevealed, isCorrect, targetSemis, targetMeta]);

  return (
    <div className="calmPracticeTabBody calmTabEnter">
      <section className="calmStageCard calmEarMainCard">
        <div className="calmEarTopStrip">
          <div className="calmMiniSeg" role="group" aria-label="Dạng luyện tai">
            {(["Quãng", "Âm giai", "Cao độ"] as const).map((m) => (
              <button
                type="button"
                key={m}
                aria-pressed={subMode === m}
                onClick={() => setSubMode(m)}
              >
                {m}
              </button>
            ))}
          </div>

          <div className="calmEarTopRight">
            <div className="calmMiniSeg" role="group" aria-label="Độ khó">
              {(["Cơ bản", "Trung cấp", "Nâng cao"] as const).map((d) => (
                <button
                  type="button"
                  key={d}
                  aria-pressed={difficulty === d}
                  onClick={() => setDifficulty(d)}
                >
                  {d}
                </button>
              ))}
            </div>
            <span className="calmRoundPill studioMono">
              Câu {(qIndex % 8) + 1} / 8
            </span>
          </div>
        </div>

        {/* Interval Contour Canvas */}
        <div className="calmContourBox">
          <canvas
            ref={canvasRef}
            className="calmContourCanvas"
            aria-label="Đồ thị cung quãng"
          />
        </div>

        {/* Playback Controls */}
        <div className="calmEarPlayRow">
          <button
            type="button"
            className="calmChampagneBtn"
            onClick={() => playQuestion(false)}
          >
            <Play />
            <span>Nghe câu hỏi</span>
            <kbd>Space</kbd>
          </button>
          <button
            type="button"
            className="calmSubtleBtn"
            onClick={() => playQuestion(true)}
          >
            Nghe từng nốt <kbd>R</kbd>
          </button>
          <button
            type="button"
            className="calmSubtleBtn"
            onClick={playRootC4}
          >
            Nghe nốt gốc C4 <kbd>G</kbd>
          </button>
          <button
            type="button"
            className={"calmSubtleBtn" + (harmonic ? " isActive" : "")}
            aria-pressed={harmonic}
            onClick={() => setHarmonic((v) => !v)}
          >
            {harmonic ? "Hòa thanh" : "Giai điệu"}
          </button>
          {isRevealed && (
            <button
              type="button"
              className="calmChampagneBtn"
              onClick={nextQuestion}
            >
              Câu tiếp →
            </button>
          )}
        </div>

        {/* 2×4 Answer Grid (Keys 1-8) */}
        <div
          className={
            "calmIntervalGrid" + (shakeWrong ? " isShake" : "")
          }
          role="group"
          aria-label="8 lựa chọn quãng"
        >
          {INTERVALS.map((item) => {
            const isTarget = item.semitones === targetSemis;
            const isPicked = picked === item.semitones;
            const stateClass = isRevealed
              ? isTarget
                ? " isCorrect"
                : isPicked
                  ? " isWrong"
                  : " isDim"
              : "";
            return (
              <button
                type="button"
                key={item.key}
                className={"calmIntervalBtn" + stateClass}
                disabled={isRevealed}
                onClick={() => chooseAnswer(item.semitones)}
              >
                <span>{item.label}</span>
                <kbd>{item.key}</kbd>
              </button>
            );
          })}
        </div>

        <div
          className={
            "calmEarStatusBar" +
            (isRevealed ? (isCorrect ? " isCorrect" : " isWrong") : "")
          }
          role="status"
        >
          {isRevealed
            ? isCorrect
              ? `Chính xác · ${targetMeta.label} từ C4 lên ${targetMeta.note}. Bấm Enter hoặc Câu tiếp →.`
              : `Chưa đúng · Đáp án là ${targetMeta.label} (C4 → ${targetMeta.note}). Nghe lại từng nốt bằng phím R.`
            : "Bấm Space để nghe quãng, sau đó chọn đáp án từ phím 1 đến 8."}
        </div>
      </section>

      {/* 1-Octave Reference Keyboard (C4 - C5) */}
      <section className="calmStageCard calmMiniKeysCard">
        <div className="calmMiniKeysHead">
          <span>Bàn phím tham chiếu (C4 – C5) · Bấm phím bất kỳ để nghe cao độ</span>
          <span className="studioMono">A4 = 440 Hz</span>
        </div>
        <div className="calmOctaveBoard">
          <div className="calmWhiteKeysRow">
            {OCTAVE_WHITE.map((k) => {
              const isRoot = k.midi === 60;
              const isTarget = isRevealed && k.midi === targetMidi;
              const isSounding = soundingMidi === k.midi;
              return (
                <button
                  type="button"
                  key={k.midi}
                  className={
                    "calmRefWhiteKey" +
                    (isRoot ? " isOrigin" : "") +
                    (isTarget ? " isTarget" : "") +
                    (isSounding ? " isHit" : "")
                  }
                  onClick={() => playNote(k.midi, 0, 0.55)}
                >
                  <span className="studioMono">{k.name}</span>
                </button>
              );
            })}
          </div>
          {OCTAVE_BLACK.map((bk) => {
            const isTarget = isRevealed && bk.midi === targetMidi;
            const isSounding = soundingMidi === bk.midi;
            return (
              <button
                type="button"
                key={bk.midi}
                aria-label={"MIDI " + bk.midi}
                style={{ left: `${bk.leftPct}%` }}
                className={
                  "calmRefBlackKey" +
                  (isTarget ? " isTarget" : "") +
                  (isSounding ? " isHit" : "")
                }
                onClick={() => playNote(bk.midi, 0, 0.55)}
              />
            );
          })}
        </div>
      </section>
    </div>
  );
}
