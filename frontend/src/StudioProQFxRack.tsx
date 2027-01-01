import { useEffect, useRef, useState } from "react";
import { RotateCcw } from "lucide-react";
import { StudioKnob } from "./StudioKnob";
import {
  DEFAULT_PROQ_BANDS,
  type OutboardFxState,
  type ProQBand,
  type StudioMeterSnapshot,
} from "./studioTypes";

interface StudioProQFxRackProps {
  bands: ProQBand[];
  outboard: OutboardFxState;
  meterRef: React.MutableRefObject<StudioMeterSnapshot>;
  onChangeBands: (next: ProQBand[]) => void;
  onChangeOutboard: (patch: Partial<OutboardFxState>) => void;
}

const MIN_FREQ = 30;
const MAX_FREQ = 16000;
const MIN_DB = -12;
const MAX_DB = 12;

function freqToX(freq: number, width: number): number {
  const logMin = Math.log10(MIN_FREQ);
  const logMax = Math.log10(MAX_FREQ);
  return (
    ((Math.log10(Math.max(MIN_FREQ, Math.min(MAX_FREQ, freq))) - logMin) /
      (logMax - logMin)) *
    width
  );
}

function xToFreq(x: number, width: number): number {
  const logMin = Math.log10(MIN_FREQ);
  const logMax = Math.log10(MAX_FREQ);
  const ratio = Math.max(0, Math.min(1, x / (width || 1)));
  return Math.round(Math.pow(10, logMin + ratio * (logMax - logMin)));
}

function dbToY(db: number, height: number): number {
  const ratio =
    (MAX_DB - Math.max(MIN_DB, Math.min(MAX_DB, db))) / (MAX_DB - MIN_DB);
  return 16 + ratio * (height - 34);
}

function yToDb(y: number, height: number): number {
  const ratio = (y - 16) / Math.max(1, height - 34);
  const db = MAX_DB - ratio * (MAX_DB - MIN_DB);
  return Math.round(Math.max(MIN_DB, Math.min(MAX_DB, db)) * 10) / 10;
}

function evalBandDb(band: ProQBand, f: number): number {
  const oct = Math.log2(Math.max(1, f) / Math.max(1, band.freq));
  if (band.type === "lowshelf") {
    const s = 1 / (1 + Math.exp(oct * (1.8 + band.q)));
    return band.gain * s;
  }
  if (band.type === "highshelf") {
    const s = 1 / (1 + Math.exp(-oct * (1.8 + band.q)));
    return band.gain * s;
  }
  const bw = 0.85 / Math.max(0.35, band.q);
  return band.gain * Math.exp(-(oct * oct) / (2 * bw * bw));
}

function formatFreq(f: number): string {
  return f >= 1000
    ? `${(f / 1000).toFixed(f >= 10000 ? 1 : 2)} kHz`
    : `${Math.round(f)} Hz`;
}

export function StudioProQFxRack({
  bands,
  outboard,
  meterRef,
  onChangeBands,
  onChangeOutboard,
}: StudioProQFxRackProps) {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const grFillRef = useRef<HTMLSpanElement>(null);
  const grValRef = useRef<HTMLElement>(null);
  const [selectedBandId, setSelectedBandId] = useState<string>(
    bands[1]?.id ?? "lmid",
  );
  const dragBandRef = useRef<string | null>(null);
  const hoverBandRef = useRef<string | null>(null);
  const bandsRef = useRef(bands);
  bandsRef.current = bands;

  useEffect(() => {
    let raf = 0;
    let smoothGr = 0;

    const renderFrame = () => {
      const m = meterRef.current;
      const canvas = canvasRef.current;
      if (canvas) {
        const rect = canvas.getBoundingClientRect();
        if (rect.width > 30 && rect.height > 30) {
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

            ctx.fillStyle = "#090B10";
            ctx.fillRect(0, 0, w, h);

            const gridFreqs = [
              30, 60, 100, 250, 500, 1000, 2500, 5000, 10000, 16000,
            ];
            ctx.strokeStyle = "rgba(255, 255, 255, 0.05)";
            ctx.lineWidth = 1;
            ctx.font = "500 9px 'JetBrains Mono', monospace";
            ctx.fillStyle = "rgba(156, 166, 184, 0.55)";
            ctx.textAlign = "center";

            for (const gf of gridFreqs) {
              const gx = Math.round(freqToX(gf, w)) + 0.5;
              ctx.beginPath();
              ctx.moveTo(gx, 10);
              ctx.lineTo(gx, h - 18);
              ctx.stroke();
              const lbl = gf >= 1000 ? `${gf / 1000}k` : String(gf);
              ctx.fillText(lbl, gx, h - 5);
            }

            for (const db of [-12, -6, 0, 6, 12]) {
              const gy = Math.round(dbToY(db, h)) + 0.5;
              ctx.strokeStyle =
                db === 0
                  ? "rgba(255, 255, 255, 0.14)"
                  : "rgba(255, 255, 255, 0.045)";
              ctx.beginPath();
              ctx.moveTo(0, gy);
              ctx.lineTo(w, gy);
              ctx.stroke();
              ctx.fillStyle = "rgba(156, 166, 184, 0.45)";
              ctx.textAlign = "right";
              ctx.fillText(`${db > 0 ? "+" : ""}${db}`, w - 6, gy - 3);
            }

            // Real-time FFT Spectrum Fill
            if (m.playing) {
              ctx.beginPath();
              const bins = m.freqBins;
              const nyquist = 24000;
              ctx.moveTo(0, h - 18);
              for (let i = 1; i < bins.length; i++) {
                const f = (i / bins.length) * nyquist;
                if (f < MIN_FREQ || f > MAX_FREQ) continue;
                const px = freqToX(f, w);
                const norm = bins[i] / 255;
                const py = h - 18 - norm * (h - 32);
                ctx.lineTo(px, py);
              }
              ctx.lineTo(w, h - 18);
              ctx.closePath();
              const fftGrad = ctx.createLinearGradient(0, 14, 0, h - 18);
              fftGrad.addColorStop(0, "rgba(56, 189, 248, 0.24)");
              fftGrad.addColorStop(1, "rgba(56, 189, 248, 0.02)");
              ctx.fillStyle = fftGrad;
              ctx.fill();
              ctx.strokeStyle = "rgba(56, 189, 248, 0.45)";
              ctx.lineWidth = 1;
              ctx.stroke();
            }

            // Summed EQ Response Curve
            const curBands = bandsRef.current;
            const zeroY = dbToY(0, h);
            ctx.beginPath();
            for (let px = 0; px <= w; px += 3) {
              const f = xToFreq(px, w);
              let sum = 0;
              for (const b of curBands) sum += evalBandDb(b, f);
              const py = dbToY(sum, h);
              if (px === 0) ctx.moveTo(px, py);
              else ctx.lineTo(px, py);
            }
            ctx.strokeStyle = "#E5C17A";
            ctx.lineWidth = 2;
            ctx.stroke();

            ctx.lineTo(w, zeroY);
            ctx.lineTo(0, zeroY);
            ctx.closePath();
            const curveGrad = ctx.createLinearGradient(0, 16, 0, h - 18);
            curveGrad.addColorStop(0, "rgba(229, 193, 122, 0.18)");
            curveGrad.addColorStop(0.5, "rgba(229, 193, 122, 0.06)");
            curveGrad.addColorStop(1, "rgba(229, 193, 122, 0.14)");
            ctx.fillStyle = curveGrad;
            ctx.fill();

            // Draw 4 glowing draggable EQ nodes
            for (const b of curBands) {
              const nx = freqToX(b.freq, w);
              const ny = dbToY(b.gain, h);
              const isActive =
                b.id === selectedBandId ||
                b.id === dragBandRef.current ||
                b.id === hoverBandRef.current;

              ctx.fillStyle = isActive ? `${b.color}3c` : `${b.color}20`;
              ctx.beginPath();
              ctx.arc(nx, ny, isActive ? 13 : 9, 0, Math.PI * 2);
              ctx.fill();

              ctx.fillStyle = "#101319";
              ctx.strokeStyle = b.color;
              ctx.lineWidth = isActive ? 2.4 : 1.8;
              ctx.beginPath();
              ctx.arc(nx, ny, 5.5, 0, Math.PI * 2);
              ctx.fill();
              ctx.stroke();
            }
          }
        }
      }

      const targetGr = m.playing ? Math.min(12, m.gainReductionDb) : 0;
      smoothGr += (targetGr - smoothGr) * 0.25;
      if (grFillRef.current) {
        grFillRef.current.style.width = `${Math.min(100, (smoothGr / 12) * 100)}%`;
      }
      if (grValRef.current) {
        grValRef.current.textContent = m.playing
          ? `-${smoothGr.toFixed(1)} dB`
          : "0.0 dB";
      }

      raf = requestAnimationFrame(renderFrame);
    };

    raf = requestAnimationFrame(renderFrame);
    return () => cancelAnimationFrame(raf);
  }, [meterRef, selectedBandId]);

  function findHitBand(clientX: number, clientY: number): ProQBand | null {
    const canvas = canvasRef.current;
    if (!canvas) return null;
    const rect = canvas.getBoundingClientRect();
    const px = clientX - rect.left;
    const py = clientY - rect.top;

    let hit: ProQBand | null = null;
    let bestDist = 28;
    for (const b of bandsRef.current) {
      const nx = freqToX(b.freq, rect.width);
      const ny = dbToY(b.gain, rect.height);
      const d = Math.hypot(px - nx, py - ny);
      if (d < bestDist) {
        bestDist = d;
        hit = b;
      }
    }
    return hit;
  }

  function onCanvasPointerDown(e: React.PointerEvent<HTMLCanvasElement>) {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const hit = findHitBand(e.clientX, e.clientY);
    if (!hit) return;

    e.preventDefault();
    const hitId = hit.id;
    dragBandRef.current = hitId;
    setSelectedBandId(hitId);

    if (e.altKey) {
      onChangeBands(
        bandsRef.current.map((b) => (b.id === hitId ? { ...b, gain: 0 } : b)),
      );
      dragBandRef.current = null;
      return;
    }

    const startX = e.clientX;
    const startY = e.clientY;
    const startFreq = hit.freq;
    const startGain = hit.gain;

    const onMove = (ev: PointerEvent) => {
      let nextFreq: number;
      let nextGain: number;
      if (ev.shiftKey) {
        const dx = (ev.clientX - startX) * 0.2;
        const dy = (ev.clientY - startY) * 0.2;
        nextFreq = xToFreq(freqToX(startFreq, rect.width) + dx, rect.width);
        nextGain = yToDb(dbToY(startGain, rect.height) + dy, rect.height);
      } else {
        nextFreq = xToFreq(ev.clientX - rect.left, rect.width);
        nextGain = yToDb(ev.clientY - rect.top, rect.height);
      }
      onChangeBands(
        bandsRef.current.map((b) =>
          b.id === hitId ? { ...b, freq: nextFreq, gain: nextGain } : b,
        ),
      );
    };
    const onUp = () => {
      dragBandRef.current = null;
      window.removeEventListener("pointermove", onMove);
      window.removeEventListener("pointerup", onUp);
    };
    window.addEventListener("pointermove", onMove);
    window.addEventListener("pointerup", onUp);
  }

  function onCanvasDoubleClick(e: React.MouseEvent<HTMLCanvasElement>) {
    const hit = findHitBand(e.clientX, e.clientY);
    if (!hit) return;
    setSelectedBandId(hit.id);
    onChangeBands(
      bandsRef.current.map((b) => (b.id === hit.id ? { ...b, gain: 0 } : b)),
    );
  }

  const activeRef = useRef(selectedBandId);
  activeRef.current = selectedBandId;
  const onChangeBandsRef = useRef(onChangeBands);
  onChangeBandsRef.current = onChangeBands;

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const handleWheel = (e: WheelEvent) => {
      e.preventDefault();
      const rect = canvas.getBoundingClientRect();
      const px = e.clientX - rect.left;
      const py = e.clientY - rect.top;
      let hit: ProQBand | null = null;
      let bestDist = 28;
      for (const b of bandsRef.current) {
        const d = Math.hypot(
          px - freqToX(b.freq, rect.width),
          py - dbToY(b.gain, rect.height),
        );
        if (d < bestDist) {
          bestDist = d;
          hit = b;
        }
      }
      const target =
        hit ?? bandsRef.current.find((b) => b.id === activeRef.current);
      if (!target) return;
      setSelectedBandId(target.id);
      const dir = e.deltaY < 0 ? 1 : -1;
      const step = e.shiftKey ? 0.08 : 0.2;
      const nextQ =
        Math.round(Math.max(0.4, Math.min(6.0, target.q + dir * step)) * 10) /
        10;
      onChangeBandsRef.current(
        bandsRef.current.map((b) =>
          b.id === target.id ? { ...b, q: nextQ } : b,
        ),
      );
    };
    canvas.addEventListener("wheel", handleWheel, { passive: false });
    return () => canvas.removeEventListener("wheel", handleWheel);
  }, []);

  const activeBand = bands.find((b) => b.id === selectedBandId) ?? bands[0];

  return (
    <div className="stProQDock">
      {/* Top Half: Pro-Q Spectrum EQ Canvas */}
      <div className="stProQTop">
        <div className="stProQHead">
          <div className="stProQHeadLeft">
            <span className="stProQTitle studioMono">PRO-Q SPECTRUM EQ</span>
            <span
              className="stProQReadoutBadge studioMono"
              data-testid="proq-active-readout"
              style={{ color: activeBand.color }}
            >
              {activeBand.label}: {activeBand.gain >= 0 ? "+" : ""}
              {activeBand.gain.toFixed(1)} dB @ {formatFreq(activeBand.freq)} ·
              Q {activeBand.q.toFixed(1)}
            </span>
            <div className="stProQBandPills">
              {bands.map((b) => (
                <button
                  key={b.id}
                  type="button"
                  className={`stProQBandPill studioMono${b.id === activeBand.id ? " isActive" : ""}`}
                  style={
                    b.id === activeBand.id
                      ? { borderColor: `${b.color}80`, color: b.color }
                      : undefined
                  }
                  onClick={() => setSelectedBandId(b.id)}
                >
                  <i style={{ background: b.color }} aria-hidden="true" />
                  <span>{formatFreq(b.freq)}</span>
                </button>
              ))}
            </div>
          </div>

          <button
            type="button"
            className="stPlMiniBtn"
            title="Đưa cả 4 băng EQ về phẳng 0.0 dB"
            onClick={() =>
              onChangeBands(
                DEFAULT_PROQ_BANDS.map((b) => ({ ...b, gain: 0 })),
              )
            }
          >
            <RotateCcw />
            <span>Reset EQ</span>
          </button>
        </div>

        <div className="stProQCanvasWrap">
          <canvas
            ref={canvasRef}
            className="stProQCanvas"
            data-testid="proq-canvas"
            aria-label="Đồ thị Pro-Q Spectrum EQ — kéo điểm chỉnh Hz/dB, cuộn chuột chỉnh Q, nháy đúp về 0 dB"
            title="Kéo 4 điểm EQ · Shift tinh chỉnh · Cuộn chuột chỉnh độ rộng Q · Nháy đúp về 0.0 dB"
            onPointerDown={onCanvasPointerDown}
            onPointerMove={(e) => {
              hoverBandRef.current = findHitBand(e.clientX, e.clientY)?.id ?? null;
            }}
            onDoubleClick={onCanvasDoubleClick}
          />
        </div>
      </div>

      {/* Bottom Half: 3 Outboard Hardware Rack Units */}
      <div className="stOutboardRow">
        {/* Unit 1: Tape Saturator */}
        <div className="stRackUnit">
          <i className="stScrew tl" aria-hidden="true" />
          <i className="stScrew tr" aria-hidden="true" />
          <div className="stRackUnitHead">
            <span className="studioMono">TAPE SATURATOR</span>
            <small className="studioMono">IPS · 15</small>
          </div>
          <div className="stRackUnitBody">
            <StudioKnob
              label="DRIVE"
              value={outboard.tapeDrive}
              min={0}
              max={100}
              defaultValue={18}
              unit="%"
              accent="#F59E0B"
              onChange={(v) => onChangeOutboard({ tapeDrive: v })}
            />
            <div className="stTapeInfo">
              <span className="studioMono">HARMONIC WARMTH</span>
              <small>Bão hòa mềm dải trầm &amp; kết dính bus master.</small>
            </div>
          </div>
        </div>

        {/* Unit 2: SSL G-Bus Compressor */}
        <div className="stRackUnit isComp">
          <i className="stScrew tl" aria-hidden="true" />
          <i className="stScrew tr" aria-hidden="true" />
          <div className="stRackUnitHead">
            <span className="studioMono">SSL G-BUS COMP</span>
            <strong ref={grValRef} className="stGrReadout studioMono">
              0.0 dB
            </strong>
          </div>
          <div className="stGrMeterBar" aria-hidden="true">
            <span className="studioMono">GR</span>
            <div className="stGrTrack">
              <span ref={grFillRef} className="stGrFill" />
            </div>
            <span className="studioMono">-12</span>
          </div>
          <div className="stRackUnitKnobs">
            <StudioKnob
              label="THRESH"
              value={outboard.compThresh}
              min={-36}
              max={0}
              defaultValue={-16}
              unit="dB"
              size="sm"
              accent="#E5C17A"
              onChange={(v) => onChangeOutboard({ compThresh: v })}
            />
            <StudioKnob
              label="RATIO"
              value={outboard.compRatio}
              min={1}
              max={10}
              defaultValue={4}
              size="sm"
              accent="#F59E0B"
              formatValue={(v) => `${Math.round(v)}:1`}
              onChange={(v) => onChangeOutboard({ compRatio: v })}
            />
            <StudioKnob
              label="MAKEUP"
              value={outboard.compMakeup}
              min={0}
              max={8}
              step={0.5}
              defaultValue={1.5}
              size="sm"
              accent="#34D399"
              formatValue={(v) => `+${v.toFixed(1)}dB`}
              onChange={(v) => onChangeOutboard({ compMakeup: v })}
            />
          </div>
        </div>

        {/* Unit 3: Studio Plate Reverb */}
        <div className="stRackUnit">
          <i className="stScrew tl" aria-hidden="true" />
          <i className="stScrew tr" aria-hidden="true" />
          <div className="stRackUnitHead">
            <span className="studioMono">STUDIO PLATE REVERB</span>
            <small className="studioMono">EMT · 140</small>
          </div>
          <div className="stRackUnitKnobs">
            <StudioKnob
              label="MIX"
              value={outboard.reverbMix}
              min={0}
              max={100}
              defaultValue={22}
              unit="%"
              size="sm"
              accent="#38BDF8"
              onChange={(v) => onChangeOutboard({ reverbMix: v })}
            />
            <StudioKnob
              label="DECAY"
              value={outboard.reverbDecay}
              min={0.4}
              max={4.0}
              step={0.1}
              defaultValue={1.4}
              size="sm"
              accent="#A78BFA"
              formatValue={(v) => `${v.toFixed(1)}s`}
              onChange={(v) => onChangeOutboard({ reverbDecay: v })}
            />
          </div>
        </div>
      </div>
    </div>
  );
}
