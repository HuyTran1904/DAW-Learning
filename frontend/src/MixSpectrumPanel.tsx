import { useEffect, useRef } from "react";
import { UploadCloud } from "lucide-react";
import type { Analysis } from "./models";

export type SpectrumBandId = "all" | "sub" | "bass" | "lowmid" | "midvocal" | "high";

export const SPECTRUM_BANDS: readonly {
  id: SpectrumBandId;
  label: string;
  lo: number;
  hi: number;
  center: number;
  color: string;
}[] = [
  { id: "sub", label: "Sub", lo: 20, hi: 60, center: 42, color: "#E5C17A" },
  { id: "bass", label: "Bass", lo: 60, hi: 200, center: 110, color: "#F59E0B" },
  { id: "lowmid", label: "Low-Mid", lo: 200, hi: 600, center: 310, color: "#38BDF8" },
  { id: "midvocal", label: "Mid-Vocal", lo: 600, hi: 4000, center: 2200, color: "#A78BFA" },
  { id: "high", label: "High", lo: 4000, hi: 20000, center: 9500, color: "#34D399" },
] as const;

interface MixSpectrumPanelProps {
  file?: File;
  data?: Analysis;
  busy: boolean;
  playing: boolean;
  compareRef: boolean;
  dragOver: boolean;
  activeBand: SpectrumBandId;
  calloutText?: string;
  onSelectBand: (band: SpectrumBandId) => void;
  onPickFile: () => void;
  rangeStrip?: React.ReactNode;
}

const MIN_F = 20;
const MAX_F = 20000;
const MIN_DB = -72;
const MAX_DB = 0;

function fToX(f: number, w: number): number {
  const lo = Math.log10(MIN_F);
  const hi = Math.log10(MAX_F);
  const clamped = Math.max(MIN_F, Math.min(MAX_F, f));
  return ((Math.log10(clamped) - lo) / (hi - lo)) * w;
}

function dbToY(db: number, h: number): number {
  const clamped = Math.max(MIN_DB, Math.min(MAX_DB, db));
  const ratio = (MAX_DB - clamped) / (MAX_DB - MIN_DB);
  return 16 + ratio * (h - 36);
}

/** Smooth Pop/R&B target reference spectral tilt curve (20Hz-20kHz) */
function refCurveDb(f: number): number {
  if (f < 55) return -32 + (f - 20) * 0.28;
  if (f < 160) return -22 - (f - 55) * 0.03;
  if (f < 600) return -25 - Math.log2(f / 160) * 3.2;
  if (f < 4000) return -31 - Math.log2(f / 600) * 2.4;
  return -37.5 - Math.log2(f / 4000) * 5.2;
}

export function MixSpectrumPanel({
  file,
  data,
  busy,
  playing,
  compareRef,
  dragOver,
  activeBand,
  calloutText,
  onSelectBand,
  onPickFile,
  rangeStrip,
}: MixSpectrumPanelProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    let raf = 0;
    const render = (ts: number) => {
      const canvas = canvasRef.current;
      if (canvas) {
        const rect = canvas.getBoundingClientRect();
        if (rect.width > 40 && rect.height > 40) {
          const dpr = Math.min(window.devicePixelRatio || 1, 2);
          const bw = Math.round(rect.width * dpr);
          const bh = Math.round(rect.height * dpr);
          if (canvas.width !== bw || canvas.height !== bh) {
            canvas.width = bw;
            canvas.height = bh;
          }
          const ctx = canvas.getContext("2d");
          if (ctx) {
            ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
            const w = rect.width;
            const h = rect.height;

            // Deep silky canvas floor
            const bg = ctx.createLinearGradient(0, 0, 0, h);
            bg.addColorStop(0, "#0A0D14");
            bg.addColorStop(1, "#080A0F");
            ctx.fillStyle = bg;
            ctx.fillRect(0, 0, w, h);

            // Highlight active frequency band zone
            const selBand = SPECTRUM_BANDS.find((b) => b.id === activeBand);
            if (selBand) {
              const x0 = fToX(selBand.lo, w);
              const x1 = fToX(selBand.hi, w);
              const bandGrad = ctx.createLinearGradient(0, 12, 0, h - 20);
              bandGrad.addColorStop(0, `${selBand.color}24`);
              bandGrad.addColorStop(1, `${selBand.color}06`);
              ctx.fillStyle = bandGrad;
              ctx.fillRect(x0, 12, x1 - x0, h - 32);

              ctx.strokeStyle = `${selBand.color}55`;
              ctx.lineWidth = 1;
              ctx.beginPath();
              ctx.moveTo(x0 + 0.5, 12);
              ctx.lineTo(x0 + 0.5, h - 20);
              ctx.moveTo(x1 + 0.5, 12);
              ctx.lineTo(x1 + 0.5, h - 20);
              ctx.stroke();
            }

            // Vertical log frequency lines & labels
            const gridFreqs = [30, 60, 100, 200, 500, 1000, 2000, 5000, 10000, 16000];
            ctx.strokeStyle = "rgba(255, 255, 255, 0.048)";
            ctx.lineWidth = 1;
            ctx.font = "500 9.5px 'JetBrains Mono', monospace";
            ctx.fillStyle = "rgba(143, 152, 168, 0.55)";
            ctx.textAlign = "center";

            for (const gf of gridFreqs) {
              const gx = Math.round(fToX(gf, w)) + 0.5;
              ctx.beginPath();
              ctx.moveTo(gx, 12);
              ctx.lineTo(gx, h - 20);
              ctx.stroke();
              ctx.fillText(gf >= 1000 ? `${gf / 1000}k` : String(gf), gx, h - 5);
            }

            // Horizontal dB lines
            for (const db of [0, -18, -36, -54, -72]) {
              const gy = Math.round(dbToY(db, h)) + 0.5;
              ctx.strokeStyle =
                db === -18
                  ? "rgba(255, 255, 255, 0.09)"
                  : "rgba(255, 255, 255, 0.04)";
              ctx.beginPath();
              ctx.moveTo(0, gy);
              ctx.lineTo(w, gy);
              ctx.stroke();
              ctx.fillStyle = "rgba(143, 152, 168, 0.45)";
              ctx.textAlign = "right";
              ctx.fillText(`${db}`, w - 6, gy - 3);
            }

            // Dashed Reference Curve (always subtle when Tham chiếu active or comparison)
            ctx.save();
            ctx.setLineDash([4, 4]);
            ctx.strokeStyle = compareRef
              ? "rgba(229, 193, 122, 0.85)"
              : "rgba(148, 163, 184, 0.25)";
            ctx.lineWidth = compareRef ? 1.8 : 1.1;
            ctx.beginPath();
            for (let px = 0; px <= w; px += 4) {
              const ratio = px / w;
              const f = Math.pow(
                10,
                Math.log10(MIN_F) + ratio * (Math.log10(MAX_F) - Math.log10(MIN_F)),
              );
              const py = dbToY(refCurveDb(f), h);
              if (px === 0) ctx.moveTo(px, py);
              else ctx.lineTo(px, py);
            }
            ctx.stroke();
            ctx.restore();

            // Real Welch FFT Spectrum from measured data
            if (data && data.frequencies.length > 1 && data.db.length > 1) {
              const breathe = playing ? Math.sin(ts * 0.008) * 1.4 : 0;
              ctx.beginPath();
              let started = false;
              let firstX = 0;
              let lastX = w;
              for (let i = 0; i < data.frequencies.length; i++) {
                const f = data.frequencies[i];
                if (f < MIN_F || f > MAX_F) continue;
                const px = fToX(f, w);
                const val = data.db[i] + (playing ? breathe * Math.sin(i * 0.4 + ts * 0.005) : 0);
                const py = dbToY(val, h);
                if (!started) {
                  ctx.moveTo(px, py);
                  firstX = px;
                  started = true;
                } else {
                  ctx.lineTo(px, py);
                  lastX = px;
                }
              }
              if (started) {
                ctx.strokeStyle = "#38BDF8";
                ctx.lineWidth = 2;
                ctx.stroke();

                ctx.lineTo(lastX, h - 20);
                ctx.lineTo(firstX, h - 20);
                ctx.closePath();
                const fillGrad = ctx.createLinearGradient(0, 16, 0, h - 20);
                fillGrad.addColorStop(0, "rgba(56, 189, 248, 0.24)");
                fillGrad.addColorStop(1, "rgba(56, 189, 248, 0.01)");
                ctx.fillStyle = fillGrad;
                ctx.fill();
              }
            } else {
              // Subtle calm calibrated floor line when no measurement yet
              ctx.strokeStyle = "rgba(56, 189, 248, 0.22)";
              ctx.lineWidth = 1.25;
              ctx.beginPath();
              const baseY = dbToY(-62, h);
              ctx.moveTo(0, baseY);
              ctx.lineTo(w, baseY);
              ctx.stroke();
            }

            // Callout pin on selected band
            if (selBand) {
              const cx = fToX(selBand.center, w);
              let cy = dbToY(refCurveDb(selBand.center), h);
              if (data && data.frequencies.length > 1) {
                let nearestIdx = 0;
                let bestDiff = Infinity;
                for (let i = 0; i < data.frequencies.length; i++) {
                  const diff = Math.abs(data.frequencies[i] - selBand.center);
                  if (diff < bestDiff) {
                    bestDiff = diff;
                    nearestIdx = i;
                  }
                }
                cy = dbToY(data.db[nearestIdx] ?? -36, h);
              }

              ctx.fillStyle = `${selBand.color}33`;
              ctx.beginPath();
              ctx.arc(cx, cy, 11, 0, Math.PI * 2);
              ctx.fill();

              ctx.fillStyle = "#0F131B";
              ctx.strokeStyle = selBand.color;
              ctx.lineWidth = 2.2;
              ctx.beginPath();
              ctx.arc(cx, cy, 5, 0, Math.PI * 2);
              ctx.fill();
              ctx.stroke();

              const badgeText = calloutText || `${selBand.label} · ${selBand.lo}–${selBand.hi >= 1000 ? `${selBand.hi / 1000}k` : selBand.hi} Hz`;
              ctx.font = "600 10px 'JetBrains Mono', monospace";
              const tw = ctx.measureText(badgeText).width + 16;
              const bx = Math.max(8, Math.min(w - tw - 8, cx - tw / 2));
              const by = Math.max(14, cy - 30);
              ctx.fillStyle = "rgba(15, 19, 27, 0.92)";
              ctx.strokeStyle = `${selBand.color}88`;
              ctx.lineWidth = 1;
              ctx.beginPath();
              ctx.roundRect(bx, by, tw, 20, 6);
              ctx.fill();
              ctx.stroke();

              ctx.fillStyle = "#EEF1F6";
              ctx.textAlign = "left";
              ctx.fillText(badgeText, bx + 8, by + 13.5);
            }
          }
        }
      }
      if (playing) {
        raf = requestAnimationFrame(render);
      }
    };

    raf = requestAnimationFrame(render);
    return () => cancelAnimationFrame(raf);
  }, [data, playing, compareRef, activeBand, calloutText]);

  return (
    <section
      className={`calm-card mxSpectrumCard${dragOver ? " isDragOver" : ""}`}
      aria-label="Phổ tần logarit Spectrum EQ"
    >
      <div className="mxPanelHead">
        <div className="mxPanelHeadLeft">
          <h2>Phổ tần logarit · Spectrum EQ</h2>
          <div className="mxBandPills" role="group" aria-label="Chọn dải tần số">
            {SPECTRUM_BANDS.map((b) => {
              const isSelected = activeBand === b.id;
              return (
                <button
                  key={b.id}
                  type="button"
                  aria-pressed={isSelected}
                  className={`mxBandPill${isSelected ? " isActive" : ""}`}
                  style={
                    isSelected
                      ? { borderColor: `${b.color}88`, color: b.color }
                      : undefined
                  }
                  onClick={() => onSelectBand(isSelected ? "all" : b.id)}
                >
                  {b.label}
                </button>
              );
            })}
          </div>
        </div>

        <span className="mxSpecCaption studioMono">
          Welch FFT · 100% cục bộ · 20 Hz – 20 kHz
        </span>
      </div>

      <div className="mxCanvasStage">
        <canvas
          ref={canvasRef}
          aria-label="Đồ thị phổ tần Welch FFT 20 Hz đến 20 kHz"
        />

        {/* Single unified drag-and-drop overlay ONLY when no file loaded */}
        {!file && (
          <div
            className="mxDropOverlay"
            role="button"
            tabIndex={0}
            onClick={onPickFile}
            onKeyDown={(e) => {
              if (e.key === "Enter" || e.key === " ") {
                e.preventDefault();
                onPickFile();
              }
            }}
          >
            <span className="mxDropIcon">
              <UploadCloud aria-hidden="true" />
            </span>
            <strong>Kéo thả tệp WAV, FLAC hoặc MP3 trực tiếp lên đồ thị</strong>
            <small>
              Tối đa 96 MiB · 300s · Phân tích DSP 100% cục bộ trên máy
            </small>
          </div>
        )}

        {busy && (
          <div className="mxBusyOverlay" aria-live="polite">
            <span className="studioMono">Đang tính phổ Welch FFT cục bộ…</span>
          </div>
        )}
      </div>

      {rangeStrip}
    </section>
  );
}
