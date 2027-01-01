import { useCallback, useEffect, useRef, useState } from "react";
import { Play } from "lucide-react";

const BASS_NOTES = ["", "C2", "G1", "Ab1", "Bb1"] as const;
const INITIAL_LANE: string[] = [
  "C2", "", "", "", "", "G1", "", "",
  "", "Ab1", "", "", "", "G1", "", "",
];

function noteToHz(label: string, semitoneOffset: number): number {
  const map: Record<string, number> = {
    C2: 65.41,
    G1: 49.0,
    Ab1: 51.91,
    Bb1: 58.27,
  };
  const base = map[label] || 65.41;
  return base * Math.pow(2, semitoneOffset / 12);
}

export type BassTelemetry = {
  tune: number;
  decayMs: number;
  sidechainPct: number;
  satPct: number;
  passed: boolean;
};

export function PracticeBassTab({
  onTelemetry,
  soloRef,
}: {
  onTelemetry: (t: BassTelemetry) => void;
  soloRef: React.MutableRefObject<(() => void) | null>;
}) {
  const [tune, setTune] = useState(-2);
  const [decayMs, setDecayMs] = useState(740);
  const [sidechainPct, setSidechainPct] = useState(25);
  const [satPct, setSatPct] = useState(30);
  const [glide, setGlide] = useState(false);
  const [lane, setLane] = useState<string[]>(INITIAL_LANE);
  const [solo808, setSolo808] = useState(false);
  const [playingStep, setPlayingStep] = useState(-1);
  const [checkStatus, setCheckStatus] = useState<string>("");
  const [passed, setPassed] = useState(false);

  const canvasRef = useRef<HTMLCanvasElement>(null);
  const ctxRef = useRef<AudioContext | null>(null);
  const animPhaseRef = useRef(0);

  const isInTarget =
    tune === 0 && decayMs >= 380 && decayMs <= 540 && sidechainPct >= 40;

  useEffect(() => {
    onTelemetry({ tune, decayMs, sidechainPct, satPct, passed });
  }, [tune, decayMs, sidechainPct, satPct, passed, onTelemetry]);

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

  const audition808 = useCallback(
    (onlySub = false) => {
      const ctx = ensureCtx();
      if (!ctx) return;
      const now = ctx.currentTime + 0.02;
      const dur = decayMs / 1000;

      // 1. Kick transient (unless solo 808)
      if (!onlySub) {
        const kickOsc = ctx.createOscillator();
        const kickGain = ctx.createGain();
        kickOsc.type = "sine";
        kickOsc.frequency.setValueAtTime(145, now);
        kickOsc.frequency.exponentialRampToValueAtTime(46, now + 0.09);
        kickGain.gain.setValueAtTime(0.45, now);
        kickGain.gain.exponentialRampToValueAtTime(0.001, now + 0.16);
        kickOsc.connect(kickGain);
        kickGain.connect(ctx.destination);
        kickOsc.start(now);
        kickOsc.stop(now + 0.18);
      }

      // 2. 808 Sub Oscillator + Soft Saturation + Sidechain Ducking
      const subOsc = ctx.createOscillator();
      const subGain = ctx.createGain();
      const duckGain = ctx.createGain();
      subOsc.type = satPct > 45 ? "triangle" : "sine";
      const baseHz = noteToHz("C2", tune);
      subOsc.frequency.setValueAtTime(glide ? baseHz * 1.12 : baseHz * 1.03, now);
      subOsc.frequency.exponentialRampToValueAtTime(
        baseHz,
        now + (glide ? 0.14 : 0.045),
      );

      const duckDepth = onlySub ? 1 : Math.max(0.08, 1 - (sidechainPct / 100) * 0.88);
      duckGain.gain.setValueAtTime(duckDepth, now);
      duckGain.gain.linearRampToValueAtTime(1, now + 0.14);

      subGain.gain.setValueAtTime(0.36, now);
      subGain.gain.exponentialRampToValueAtTime(0.001, now + dur);

      subOsc.connect(duckGain);
      duckGain.connect(subGain);
      subGain.connect(ctx.destination);
      subOsc.start(now);
      subOsc.stop(now + dur + 0.05);

      setPlayingStep(0);
      window.setTimeout(() => setPlayingStep(-1), Math.min(900, decayMs));
    },
    [ensureCtx, decayMs, tune, sidechainPct, satPct, glide],
  );

  const toggleSoloAndHear = useCallback(() => {
    setSolo808((prev) => {
      const next = !prev;
      audition808(next);
      return next;
    });
  }, [audition808]);

  soloRef.current = toggleSoloAndHear;

  const handleCheckSub = useCallback(() => {
    audition808(false);
    if (isInTarget) {
      setPassed(true);
      setCheckStatus(
        "Đạt chuẩn · 808 đúng tông C2 (0 st), đuôi gọn trước Phách 3 và Sidechain nhường Kick rõ ràng.",
      );
    } else {
      const hints: string[] = [];
      if (tune !== 0) hints.push("chỉnh Tune về 0 st (C2)");
      if (decayMs < 380 || decayMs > 540)
        hints.push("rút Decay về khoảng 380–540 ms");
      if (sidechainPct < 40) hints.push("tăng Sidechain ≥ 40%");
      setCheckStatus("Cần tinh chỉnh: " + hints.join(", ") + ".");
    }
  }, [audition808, isInTarget, tune, decayMs, sidechainPct]);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (document.querySelector("dialog[open]")) return;
      if (e.ctrlKey || e.metaKey || e.altKey || e.repeat) return;
      const el = e.target as HTMLElement | null;
      if (el && el.matches("input,textarea,select,[contenteditable]")) return;
      if (e.code === "Space") {
        e.preventDefault();
        audition808(solo808);
      } else if (e.key.toLowerCase() === "s") {
        e.preventDefault();
        toggleSoloAndHear();
      } else if (e.key === "Enter") {
        e.preventDefault();
        handleCheckSub();
      }
    }
    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [audition808, solo808, toggleSoloAndHear, handleCheckSub]);

  // Real-time 60fps Oscilloscope Canvas (Kick Transient + 808 Sub + Sidechain Envelope)
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;

    const dpr = window.devicePixelRatio || 1;
    const rect = canvas.getBoundingClientRect();
    const w = Math.max(360, Math.round(rect.width));
    const h = Math.max(190, Math.round(rect.height));
    if (canvas.width !== w * dpr || canvas.height !== h * dpr) {
      canvas.width = w * dpr;
      canvas.height = h * dpr;
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);

    const midY = h * 0.52;

    // Subtle gridlines
    ctx.strokeStyle = "rgba(255,255,255,0.045)";
    ctx.lineWidth = 1;
    [0.25, 0.52, 0.78].forEach((r) => {
      ctx.beginPath();
      ctx.moveTo(0, h * r);
      ctx.lineTo(w, h * r);
      ctx.stroke();
    });

    // Vertical Beat 3 target guide
    const beat3X = w * 0.53;
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = "rgba(229, 193, 122, 0.25)";
    ctx.beginPath();
    ctx.moveTo(beat3X, 12);
    ctx.lineTo(beat3X, h - 24);
    ctx.stroke();
    ctx.restore();

    ctx.font = '500 10.5px "JetBrains Mono", monospace';
    ctx.fillStyle = "#e5c17a";
    ctx.textAlign = "center";
    ctx.fillText("Phách 3 (Mục tiêu gọn đuôi)", beat3X, h - 8);

    // 1. Sidechain Ducking Envelope (dashed Champagne)
    const scDepth = (sidechainPct / 100) * 0.72;
    const scReleaseX = w * 0.24;
    ctx.save();
    ctx.setLineDash([4, 4]);
    ctx.strokeStyle = "rgba(229, 193, 122, 0.78)";
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    for (let x = 0; x <= w; x += 4) {
      const envGain =
        x < scReleaseX ? 1 - scDepth * (1 - x / scReleaseX) : 1;
      const y = h * 0.14 + (1 - envGain) * (h * 0.26);
      if (x === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
    ctx.restore();

    // 2. Kick Transient (Amber #F59E0B) — hidden in Solo 808
    if (!solo808) {
      ctx.beginPath();
      ctx.strokeStyle = "#f59e0b";
      ctx.lineWidth = 1.75;
      const kickLen = w * 0.22;
      for (let x = 0; x <= kickLen; x += 2) {
        const t = x / kickLen;
        const env = Math.pow(1 - t, 1.9);
        const freq = 2.6 + (1 - t) * 4.5;
        const y = midY - Math.sin(t * Math.PI * freq) * (h * 0.34) * env;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      ctx.stroke();
    }

    // 3. 808 Sub Wave (Cyan #38BDF8) — updates live with Tune, Decay, Sidechain, Saturation
    const decayNorm = (decayMs - 180) / (1100 - 180);
    const tailLen = w * (0.34 + decayNorm * 0.62);
    const cycles = 7.5 * Math.pow(2, tune / 12);
    const satDrive = 1 + (satPct / 100) * 1.9;

    ctx.beginPath();
    ctx.strokeStyle = "#38bdf8";
    ctx.lineWidth = 2;
    for (let x = 0; x <= w; x += 2) {
      const t = x / w;
      const decayEnv = x <= tailLen ? Math.pow(1 - x / tailLen, 1.35) : 0;
      const scEnv =
        solo808 || x >= scReleaseX
          ? 1
          : 1 - scDepth * (1 - x / scReleaseX);
      const raw = Math.sin(t * Math.PI * 2 * cycles + animPhaseRef.current);
      const shaped = Math.tanh(raw * satDrive) / Math.tanh(satDrive);
      const y = midY - shaped * (h * 0.31) * decayEnv * scEnv;
      if (x === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    ctx.stroke();
  }, [tune, decayMs, sidechainPct, satPct, solo808, playingStep]);

  return (
    <div className="calmPracticeTabBody calmTabEnter">
      <section className="calmStageCard calmBassOscCard">
        <div className="calmBassTopBar">
          <div className="calmBassTitleLeft">
            <h2>Cân 808 &amp; Nhường Kick · Giọng C thứ</h2>
            <span className="calmHzPill studioMono">
              C2 = {noteToHz("C2", tune).toFixed(1)} Hz
            </span>
          </div>

          <div className="calmBassTopRight">
            <button
              type="button"
              className="calmSubtleBtn"
              onClick={() => audition808(false)}
            >
              <Play />
              <span>Nghe cùng Kick</span>
              <kbd>Space</kbd>
            </button>
            <button
              type="button"
              className={"calmSubtleBtn" + (solo808 ? " isActive" : "")}
              aria-pressed={solo808}
              onClick={toggleSoloAndHear}
            >
              Solo 808 <kbd>S</kbd>
            </button>
            <button
              type="button"
              className="calmChampagneBtn"
              onClick={handleCheckSub}
            >
              <span>Kiểm tra Sub</span>
              <kbd>Enter</kbd>
            </button>
          </div>
        </div>

        <div className="calmOscLegendRow">
          <div className="calmOscLegendItems">
            <span>
              <i className="legDot kick" /> Kick Transient
            </span>
            <span>
              <i className="legDot sub" /> 808 Sub Wave
            </span>
            <span>
              <i className="legDash" /> Sidechain Ducking
            </span>
          </div>
          <span
            className={
              "calmBassDiagTag" +
              (tune === 0 ? " isOk" : " isWarn")
            }
          >
            {checkStatus ||
              (tune === 0
                ? "Đúng tông 0 st (C2) · Kiểm tra Decay & Sidechain"
                : `Đang lệch tông ${tune > 0 ? `+${tune}` : tune} st — chỉnh về 0 st (C2)`)}
          </span>
        </div>

        <div className="calmOscCanvasWrap">
          <canvas
            ref={canvasRef}
            className="calmOscCanvas"
            aria-label="Oscilloscope Kick và 808 Sub"
          />
        </div>
      </section>

      {/* 4 Precision Sliders (Tune, Decay, Sidechain, Saturation) */}
      <div className="calmBassControlsGrid">
        <label className="calmBassKnobCard">
          <div className="calmKnobHead">
            <span>Chỉnh cao độ (Tune)</span>
            <strong
              className={
                "studioMono " + (tune === 0 ? "valSafe" : "valWarn")
              }
            >
              {tune > 0 ? `+${tune}` : tune} st
            </strong>
          </div>
          <input
            type="range"
            className="calmNeutralSlider"
            min={-6}
            max={6}
            step={1}
            value={tune}
            style={{ "--fill": `${((tune + 6) / 12) * 100}%` } as React.CSSProperties}
            onChange={(e) => {
              setTune(+e.target.value);
              setCheckStatus("");
            }}
          />
          <div className="calmKnobScale studioMono">
            <span>-6 st</span>
            <span>0 (C2)</span>
            <span>+6 st</span>
          </div>
        </label>

        <label className="calmBassKnobCard">
          <div className="calmKnobHead">
            <span>Độ dài đuôi (Decay)</span>
            <strong className="studioMono valGold">{decayMs} ms</strong>
          </div>
          <input
            type="range"
            className="calmNeutralSlider"
            min={180}
            max={1100}
            step={10}
            value={decayMs}
            style={
              {
                "--fill": `${((decayMs - 180) / (1100 - 180)) * 100}%`,
              } as React.CSSProperties
            }
            onChange={(e) => {
              setDecayMs(+e.target.value);
              setCheckStatus("");
            }}
          />
          <div className="calmKnobScale studioMono">
            <span>180ms</span>
            <span>450ms</span>
            <span>1100ms</span>
          </div>
        </label>

        <label className="calmBassKnobCard">
          <div className="calmKnobHead">
            <span>Nhường Kick (Sidechain)</span>
            <strong className="studioMono">{sidechainPct}%</strong>
          </div>
          <input
            type="range"
            className="calmNeutralSlider"
            min={0}
            max={100}
            step={5}
            value={sidechainPct}
            style={{ "--fill": `${sidechainPct}%` } as React.CSSProperties}
            onChange={(e) => {
              setSidechainPct(+e.target.value);
              setCheckStatus("");
            }}
          />
          <div className="calmKnobScale studioMono">
            <span>0%</span>
            <span>50%</span>
            <span>100%</span>
          </div>
        </label>

        <label className="calmBassKnobCard">
          <div className="calmKnobHead">
            <span>Độ ấm (Saturation)</span>
            <strong className="studioMono">{satPct}%</strong>
          </div>
          <input
            type="range"
            className="calmNeutralSlider"
            min={0}
            max={80}
            step={5}
            value={satPct}
            style={{ "--fill": `${(satPct / 80) * 100}%` } as React.CSSProperties}
            onChange={(e) => {
              setSatPct(+e.target.value);
              setCheckStatus("");
            }}
          />
          <div className="calmKnobScale studioMono">
            <span>0%</span>
            <span>40%</span>
            <span>80%</span>
          </div>
        </label>
      </div>

      {/* 16-Step 808 Bass Lane with Glide Toggle */}
      <section className="calmStageCard calmBassLaneCard">
        <div className="calmBassLaneRow">
          <div className="calmBassLaneControls">
            <span className="studioMono">808 Lane</span>
            <button
              type="button"
              className={"calmGlideToggle" + (glide ? " isActive" : "")}
              aria-pressed={glide}
              onClick={() => setGlide((v) => !v)}
            >
              Glide (Slide)
            </button>
          </div>
          <div className="calmBassSteps">
            {lane.map((note, idx) => (
              <button
                type="button"
                key={idx}
                className={
                  "calmBassStepCell studioMono" +
                  (note ? " hasNote" : "") +
                  (playingStep === idx ? " isPlaying" : "")
                }
                aria-label={`Bước 808 ${idx + 1}: ${note || "Trống"}`}
                onClick={() => {
                  const nextIdx =
                    (BASS_NOTES.indexOf(note as (typeof BASS_NOTES)[number]) +
                      1) %
                    BASS_NOTES.length;
                  const nextNote = BASS_NOTES[nextIdx];
                  setLane((prev) =>
                    prev.map((v, i) => (i === idx ? nextNote : v)),
                  );
                  if (nextNote) audition808(solo808);
                }}
              >
                {note}
              </button>
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}
