import { useEffect, useRef, useState } from "react";
import { CheckCircle2, ChevronDown, Circle } from "lucide-react";
import type { Outcome } from "./models";
import type { MissionCheckItem, StudioMeterSnapshot } from "./studioTypes";

interface StudioAnalogMasterRackProps {
  meterRef: React.MutableRefObject<StudioMeterSnapshot>;
  taskTitle: string;
  taskHint: string;
  checklist: MissionCheckItem[];
  last: Outcome | null;
}

function drawAnalogVu(
  ctx: CanvasRenderingContext2D,
  x: number,
  y: number,
  w: number,
  h: number,
  levelNorm: number,
  label: string,
) {
  ctx.save();
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, 5);
  ctx.clip();

  // Warm backlit analog amber face
  const grad = ctx.createRadialGradient(
    x + w * 0.5,
    y + h * 0.25,
    w * 0.08,
    x + w * 0.5,
    y + h * 0.55,
    w * 0.85,
  );
  grad.addColorStop(0, "#FBE6A4");
  grad.addColorStop(0.55, "#E0B663");
  grad.addColorStop(1, "#9E7533");
  ctx.fillStyle = grad;
  ctx.fillRect(x, y, w, h);

  // Subtle top bezel shadow
  const topSh = ctx.createLinearGradient(x, y, x, y + 14);
  topSh.addColorStop(0, "rgba(18, 12, 4, 0.42)");
  topSh.addColorStop(1, "rgba(18, 12, 4, 0)");
  ctx.fillStyle = topSh;
  ctx.fillRect(x, y, w, 14);

  const cx = x + w * 0.5;
  const cy = y + h * 1.18;
  const radius = h * 0.88;

  // Scale arc: -20 dB (-44deg) to +3 dB (+44deg), 0 dB at +20deg
  const startA = -Math.PI / 2 - 0.78;
  const zeroA = -Math.PI / 2 + 0.36;
  const endA = -Math.PI / 2 + 0.78;

  ctx.lineWidth = 1.6;
  ctx.strokeStyle = "rgba(32, 22, 10, 0.78)";
  ctx.beginPath();
  ctx.arc(cx, cy, radius, startA, zeroA);
  ctx.stroke();

  ctx.lineWidth = 2.4;
  ctx.strokeStyle = "#B91C1C";
  ctx.beginPath();
  ctx.arc(cx, cy, radius, zeroA, endA);
  ctx.stroke();

  // Ticks & labels
  const marks: [number, string, boolean][] = [
    [0.04, "-20", false],
    [0.24, "-10", false],
    [0.44, "-5", false],
    [0.58, "-3", false],
    [0.73, "0", true],
    [0.95, "+3", true],
  ];
  ctx.font = "600 8px 'JetBrains Mono', monospace";
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  for (const [t, text, isRed] of marks) {
    const a = startA + t * (endA - startA);
    const r0 = radius - 3;
    const r1 = radius + 4;
    ctx.strokeStyle = isRed ? "#B91C1C" : "rgba(32, 22, 10, 0.82)";
    ctx.lineWidth = 1.1;
    ctx.beginPath();
    ctx.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0);
    ctx.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1);
    ctx.stroke();

    const rl = radius - 11;
    ctx.fillStyle = isRed ? "#991B1B" : "#24190A";
    ctx.fillText(text, cx + Math.cos(a) * rl, cy + Math.sin(a) * rl);
  }

  // Center VU label
  ctx.fillStyle = "rgba(34, 24, 10, 0.72)";
  ctx.font = "700 8.5px 'JetBrains Mono', monospace";
  ctx.fillText(label, cx, y + h * 0.64);

  // Needle angle mapped from levelNorm (0..1)
  const clamped = Math.max(0, Math.min(1, levelNorm));
  const needleA = startA + clamped * (endA - startA);
  const tipX = cx + Math.cos(needleA) * (radius + 3);
  const tipY = cy + Math.sin(needleA) * (radius + 3);

  // Needle shadow
  ctx.strokeStyle = "rgba(25, 16, 4, 0.28)";
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.moveTo(cx + 2, cy);
  ctx.lineTo(tipX + 2, tipY + 1.5);
  ctx.stroke();

  // Needle body
  ctx.strokeStyle = clamped > 0.75 ? "#991B1B" : "#18120A";
  ctx.lineWidth = 1.6;
  ctx.beginPath();
  ctx.moveTo(cx, cy);
  ctx.lineTo(tipX, tipY);
  ctx.stroke();

  // Pivot dome
  ctx.fillStyle = "#1E170E";
  ctx.beginPath();
  ctx.arc(cx, y + h + 2, 7, Math.PI, 0);
  ctx.fill();

  // Subtle glass glare highlight
  const glare = ctx.createLinearGradient(x, y, x + w * 0.65, y + h * 0.75);
  glare.addColorStop(0, "rgba(255, 255, 255, 0.22)");
  glare.addColorStop(0.35, "rgba(255, 255, 255, 0.05)");
  glare.addColorStop(1, "rgba(255, 255, 255, 0)");
  ctx.fillStyle = glare;
  ctx.fillRect(x, y, w, h);

  // Crisp inner border
  ctx.strokeStyle = "rgba(0, 0, 0, 0.55)";
  ctx.lineWidth = 1.5;
  ctx.strokeRect(x + 0.5, y + 0.5, w - 1, h - 1);
  ctx.restore();
}

export function StudioAnalogMasterRack({
  meterRef,
  taskTitle,
  taskHint,
  checklist,
  last,
}: StudioAnalogMasterRackProps) {
  const [hintOpen, setHintOpen] = useState(false);
  const vuCanvasRef = useRef<HTMLCanvasElement>(null);
  const gonioCanvasRef = useRef<HTMLCanvasElement>(null);
  const lufsRef = useRef<HTMLElement>(null);
  const peakRef = useRef<HTMLElement>(null);
  const phaseRef = useRef<HTMLElement>(null);
  const corrThumbRef = useRef<HTMLSpanElement>(null);

  useEffect(() => {
    let raf = 0;
    let needleL = 0;
    let needleR = 0;
    let lastTextTs = 0;

    const renderFrame = (ts: number) => {
      const m = meterRef.current;

      // Smooth VU ballistics
      const targetL = m.playing ? Math.min(1, Math.pow(m.peakL, 0.62) * 1.05) : 0;
      const targetR = m.playing ? Math.min(1, Math.pow(m.peakR, 0.62) * 1.05) : 0;
      needleL += (targetL - needleL) * (targetL > needleL ? 0.28 : 0.09);
      needleR += (targetR - needleR) * (targetR > needleR ? 0.28 : 0.09);

      // 1. Twin Analog Master VU
      const vuCanvas = vuCanvasRef.current;
      if (vuCanvas) {
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const rect = vuCanvas.getBoundingClientRect();
        if (rect.width > 10 && rect.height > 10) {
          const bw = Math.round(rect.width * dpr);
          const bh = Math.round(rect.height * dpr);
          if (vuCanvas.width !== bw || vuCanvas.height !== bh) {
            vuCanvas.width = bw;
            vuCanvas.height = bh;
          }
          const ctx = vuCanvas.getContext("2d");
          if (ctx) {
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
            ctx.clearRect(0, 0, rect.width, rect.height);
            const gap = 8;
            const meterW = (rect.width - gap) / 2;
            drawAnalogVu(ctx, 0, 0, meterW, rect.height, needleL, "VU · L");
            drawAnalogVu(
              ctx,
              meterW + gap,
              0,
              meterW,
              rect.height,
              needleR,
              "VU · R",
            );
          }
        }
      }

      // 2. Stereo Goniometer CRT
      const gCanvas = gonioCanvasRef.current;
      if (gCanvas) {
        const dpr = Math.min(window.devicePixelRatio || 1, 2);
        const rect = gCanvas.getBoundingClientRect();
        if (rect.width > 10 && rect.height > 10) {
          const bw = Math.round(rect.width * dpr);
          const bh = Math.round(rect.height * dpr);
          if (gCanvas.width !== bw || gCanvas.height !== bh) {
            gCanvas.width = bw;
            gCanvas.height = bh;
          }
          const ctx = gCanvas.getContext("2d");
          if (ctx) {
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
            const w = rect.width;
            const h = rect.height;
            const cx = w / 2;
            const cy = h / 2;
            const rad = Math.min(w, h) * 0.4;

            // CRT dark screen with subtle radial depth
            const bg = ctx.createRadialGradient(cx, cy, 4, cx, cy, rad * 1.45);
            bg.addColorStop(0, "#101620");
            bg.addColorStop(1, "#080B10");
            ctx.fillStyle = bg;
            ctx.fillRect(0, 0, w, h);

            // Reticle circle & diagonals
            ctx.strokeStyle = "rgba(255, 255, 255, 0.06)";
            ctx.lineWidth = 1;
            ctx.beginPath();
            ctx.arc(cx, cy, rad, 0, Math.PI * 2);
            ctx.stroke();

            ctx.beginPath();
            ctx.arc(cx, cy, rad * 0.55, 0, Math.PI * 2);
            ctx.stroke();

            const diag = rad * 0.88;
            ctx.beginPath();
            ctx.moveTo(cx - diag, cy - diag);
            ctx.lineTo(cx + diag, cy + diag);
            ctx.moveTo(cx + diag, cy - diag);
            ctx.lineTo(cx - diag, cy + diag);
            ctx.stroke();

            // L / R labels
            ctx.fillStyle = "rgba(156, 166, 184, 0.55)";
            ctx.font = "600 9px 'JetBrains Mono', monospace";
            ctx.textAlign = "left";
            ctx.fillText("L", 10, cy - rad * 0.65);
            ctx.textAlign = "right";
            ctx.fillText("R", w - 10, cy - rad * 0.65);

            // Live Lissajous signal trace when playing
            if (m.playing) {
              ctx.strokeStyle = "rgba(56, 189, 248, 0.72)";
              ctx.lineWidth = 1.25;
              ctx.beginPath();
              const len = Math.min(m.waveL.length, m.waveR.length);
              for (let i = 0; i < len; i++) {
                const l = m.waveL[i];
                const r = m.waveR[i];
                // Mid-Side rotation (45 deg)
                const mid = (l + r) * 0.707;
                const side = (r - l) * 0.707;
                const px = cx + side * rad * 1.45;
                const py = cy - mid * rad * 1.45;
                if (i === 0) ctx.moveTo(px, py);
                else ctx.lineTo(px, py);
              }
              ctx.stroke();
            } else {
              // Calm calibrated center dot when idle
              ctx.fillStyle = "rgba(52, 211, 153, 0.35)";
              ctx.beginPath();
              ctx.arc(cx, cy, 2.2, 0, Math.PI * 2);
              ctx.fill();
            }
          }
        }
      }

      // 3. Throttled monospace loudness / phase telemetry (strictly "—" when idle)
      if (ts - lastTextTs > 85) {
        lastTextTs = ts;
        if (lufsRef.current) {
          lufsRef.current.textContent =
            m.playing && m.lufsApprox !== null
              ? m.lufsApprox.toFixed(1)
              : "—";
        }
        if (peakRef.current) {
          peakRef.current.textContent =
            m.playing && m.truePeakDb !== null
              ? `${m.truePeakDb.toFixed(1)} dB`
              : "—";
        }
        if (phaseRef.current) {
          phaseRef.current.textContent =
            m.playing && m.phaseCorr !== null
              ? `${m.phaseCorr >= 0 ? "+" : ""}${m.phaseCorr.toFixed(2)}`
              : "—";
        }
        if (corrThumbRef.current) {
          const pct =
            m.playing && m.phaseCorr !== null
              ? ((m.phaseCorr + 1) / 2) * 100
              : 50;
          corrThumbRef.current.style.left = `${Math.max(4, Math.min(96, pct))}%`;
          corrThumbRef.current.style.opacity = m.playing ? "1" : "0.4";
        }
      }

      raf = requestAnimationFrame(renderFrame);
    };

    raf = requestAnimationFrame(renderFrame);
    return () => cancelAnimationFrame(raf);
  }, [meterRef]);

  return (
    <aside className="stMasterRack" aria-label="Analog Master Rack">
      {/* 1. Twin Analog Master VU */}
      <section className="stRackCard stVuCard">
        <div className="stRackCardHead">
          <span className="stRackTitle studioMono">
            <i className="stRackDot" aria-hidden="true" />
            ANALOG MASTER VU
          </span>
          <span className="stRackMeta studioMono">0 VU = -14 dBFS</span>
        </div>
        <div className="stVuCanvasBox">
          <canvas ref={vuCanvasRef} aria-label="Đồng hồ kim Analog VU L/R" />
        </div>
      </section>

      {/* 2. Stereo Goniometer & Broadcast Loudness */}
      <section className="stRackCard stGonioCard">
        <div className="stRackCardHead">
          <span className="stRackTitle studioMono">STEREO GONIOMETER</span>
          <span className="stRackMeta isEmerald studioMono">L / R PHASE</span>
        </div>

        <div className="stGonioCanvasBox">
          <canvas
            ref={gonioCanvasRef}
            aria-label="Màn hình pha Stereo Goniometer"
          />
        </div>

        <div className="stLoudnessGrid">
          <div className="stLoudCell">
            <span className="stLoudLbl studioMono">LUFS</span>
            <strong ref={lufsRef} className="stLoudVal studioMono">
              —
            </strong>
          </div>
          <div className="stLoudCell">
            <span className="stLoudLbl studioMono">TRUE PEAK</span>
            <strong ref={peakRef} className="stLoudVal studioMono isEmerald">
              —
            </strong>
          </div>
          <div className="stLoudCell">
            <span className="stLoudLbl studioMono">PHASE</span>
            <strong ref={phaseRef} className="stLoudVal studioMono">
              —
            </strong>
          </div>
        </div>

        <div className="stCorrRow" aria-hidden="true">
          <span className="studioMono">-1</span>
          <div className="stCorrTrack">
            <i className="stCorrCenter" />
            <span ref={corrThumbRef} className="stCorrThumb" />
          </div>
          <span className="studioMono">+1</span>
        </div>
      </section>

      {/* 3. Session Cue Sheet (Nhiệm vụ thực hành) */}
      <section className="stRackCard stCueCard">
        <div className="stRackCardHead">
          <span className="stRackTitle studioMono">NHIỆM VỤ THỰC HÀNH</span>
          <button
            type="button"
            className={`stCueHintBtn${hintOpen ? " isOpen" : ""}`}
            aria-expanded={hintOpen}
            onClick={() => setHintOpen((v) => !v)}
          >
            <span>Gợi ý</span>
            <ChevronDown />
          </button>
        </div>

        <strong className="stCueTaskTitle">{taskTitle}</strong>

        {hintOpen && <p className="stCueHintText">{taskHint}</p>}

        <ul className="stCueChecklist">
          {checklist.map((item) => (
            <li key={item.id} className={item.done ? "isDone" : ""}>
              <span>{item.label}</span>
              {item.done ? (
                <CheckCircle2 className="stCueIcon isDone" aria-hidden="true" />
              ) : (
                <Circle className="stCueIcon" aria-hidden="true" />
              )}
            </li>
          ))}
        </ul>

        {last && (
          <div
            className={`stCueOutcome${last.passed ? " isPass" : " isRetry"}`}
            role="status"
          >
            <strong>
              {last.passed ? "Đạt mục tiêu bài này" : "Cần thử lại"}
              {last.xp ? ` · +${last.xp} XP` : ""}
            </strong>
            <small>{last.message}</small>
          </div>
        )}
      </section>
    </aside>
  );
}
