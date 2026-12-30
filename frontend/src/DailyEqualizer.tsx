import { useEffect, useRef, useState } from "react";
import { Deck, initial, type Band } from "./deck";
import type { DailyTrial as Trial } from "./models";

function smoothSpectrumPath(points: readonly [number, number][]): string {
  if (!points.length) return "";
  if (points.length === 1)
    return `M${points[0][0].toFixed(1)} ${points[0][1].toFixed(1)}`;
  let d = `M${points[0][0].toFixed(1)} ${points[0][1].toFixed(1)}`;
  for (let i = 0; i < points.length - 1; i++) {
    const p0 = points[Math.max(0, i - 1)];
    const p1 = points[i];
    const p2 = points[i + 1];
    const p3 = points[Math.min(points.length - 1, i + 2)];
    const cp1x = p1[0] + (p2[0] - p0[0]) / 6;
    const cp1y = Math.max(2, Math.min(98, p1[1] + (p2[1] - p0[1]) / 6));
    const cp2x = p2[0] - (p3[0] - p1[0]) / 6;
    const cp2y = Math.max(2, Math.min(98, p2[1] - (p3[1] - p1[1]) / 6));
    d += ` C${cp1x.toFixed(1)} ${cp1y.toFixed(1)}, ${cp2x.toFixed(1)} ${cp2y.toFixed(1)}, ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
  }
  return d;
}

function classifyBandName(hz: number): string {
  if (hz < 60) return "Sub";
  if (hz < 250) return "Bass";
  if (hz < 600) return "Low-Mid";
  if (hz < 4500) return "High-Mid";
  return "Air";
}

export function DailyEqualizer({
  deck,
  trial,
  play,
}: {
  deck: Deck;
  trial: Trial;
  play: (i: number) => void;
}) {
  const [band, set] = useState(initial);
  const [curve, draw] = useState<number[]>([]);
  const undo = useRef<Band[]>([]);
  const open = !!trial.answer;

  useEffect(() => {
    draw(deck.band(band));
  }, [deck, band]);

  function apply(b: Band, remember = true) {
    if (remember) undo.current.push(band);
    set(b);
  }

  const clamp = (n: number, min: number, max: number) =>
    Math.min(max, Math.max(min, n));

  function drag(e: React.PointerEvent<SVGSVGElement>) {
    if (!open || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
    const r = e.currentTarget.getBoundingClientRect();
    apply(
      {
        ...band,
        hz: Math.round(
          20 *
            Math.pow(
              deck.nyquist / 20,
              clamp((e.clientX - r.left) / r.width, 0, 1),
            ),
        ),
        db:
          Math.round(
            clamp(12 - (24 * (e.clientY - r.top)) / r.height, -12, 12) * 10,
          ) / 10,
      },
      false,
    );
  }

  const stride = Math.max(1, Math.floor(trial.spectrum.length / 28));
  const sampled: [number, number][] = [];
  for (let i = 0; i < trial.spectrum.length; i += stride) {
    const end = Math.min(trial.spectrum.length, i + stride);
    let avg = 0;
    for (let j = i; j < end; j++) avg += trial.spectrum[j];
    avg /= end - i;
    const x = (i / Math.max(1, trial.spectrum.length - 1)) * 320;
    const y = clamp((-avg * 100) / 90, 8, 94);
    sampled.push([x, y]);
  }
  if (sampled.length && sampled[sampled.length - 1][0] < 319) {
    const lastV = trial.spectrum[trial.spectrum.length - 1] ?? -60;
    sampled.push([320, clamp((-lastV * 100) / 90, 8, 94)]);
  }
  const smoothLine = smoothSpectrumPath(sampled);
  const smoothArea = smoothLine ? `${smoothLine} L320 100 L0 100 Z` : "";
  const nodeX = (320 * Math.log(band.hz / 20)) / Math.log(deck.nyquist / 20);
  const nodeY = 50 - (band.db * 50) / 12;

  return (
    <section className="eq studioCard studioCardMix">
      <div className="studioCardHead">
        <div className="studioCardTitleRow">
          <span className="domainPill mix" aria-hidden="true">
            EQ / FFT
          </span>
          <h2>Phân tích phổ tần · Spectrum Analyzer</h2>
        </div>
        <span className={"eqStatusBadge" + (open ? " unlocked" : "")}>
          {open ? "EQ Mở · Kéo nút" : "Khóa khi thi ABX"}
        </span>
      </div>

      <div className="strip eqControlRow">
        {(["hz", "db", "q"] as const).map((k, i) => (
          <label key={k} className="studioMetricBox">
            <span>{["Hz", "dB", "Q"][i]}</span>
            <input
              disabled={!open}
              type="number"
              min={[20, -12, 0.1][i]}
              max={[deck.nyquist, 12, 12][i]}
              step={i ? 0.1 : 1}
              key={String(open) + band[k]}
              defaultValue={open ? band[k] : ""}
              placeholder={["2500", "0.0", "1.0"][i]}
              onKeyDown={(e) => {
                if (e.key === "Enter") e.currentTarget.blur();
              }}
              onBlur={(e) => {
                if (e.target.validity.valid && e.target.value)
                  apply({ ...band, [k]: +e.target.value });
                else e.target.value = String(band[k]);
              }}
            />
          </label>
        ))}
        <span className="eqBandPill" aria-hidden="true">
          <b>{open ? classifyBandName(band.hz) : "Ẩn (ABX)"}</b>
        </span>
      </div>

      <svg
        aria-label="Phổ tần số của A"
        viewBox="0 0 320 100"
        preserveAspectRatio="none"
        className="proEqSvg"
        style={{ touchAction: open ? "none" : "auto" }}
        onPointerDown={(e) => {
          if (open) {
            undo.current.push(band);
            e.currentTarget.setPointerCapture(e.pointerId);
            drag(e);
          }
        }}
        onPointerMove={drag}
      >
        <defs>
          <linearGradient id="proEqAreaGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#a855f7" stopOpacity="0.44" />
            <stop offset="55%" stopColor="#ec4899" stopOpacity="0.16" />
            <stop offset="100%" stopColor="#06b6d4" stopOpacity="0.02" />
          </linearGradient>
          <linearGradient id="proEqStrokeGrad" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#38bdf8" />
            <stop offset="52%" stopColor="#c084fc" />
            <stop offset="100%" stopColor="#ec4899" />
          </linearGradient>
        </defs>

        {/* Precision Studio Grid */}
        {[20, 45, 70, 92].map((y) => (
          <line
            key={y}
            x1="0"
            x2="320"
            y1={y}
            y2={y}
            stroke="rgba(255,255,255,0.06)"
            strokeWidth="0.6"
          />
        ))}
        {[46, 98, 152, 206, 260].map((x) => (
          <line
            key={x}
            x1={x}
            x2={x}
            y1="0"
            y2="100"
            stroke="rgba(255,255,255,0.045)"
            strokeWidth="0.6"
          />
        ))}

        {smoothArea && (
          <path fill="url(#proEqAreaGrad)" stroke="none" d={smoothArea} />
        )}
        {smoothLine && (
          <path
            fill="none"
            stroke="url(#proEqStrokeGrad)"
            strokeWidth="1.8"
            d={smoothLine}
          />
        )}
        <g fill="#7c879e" fontSize="8" fontFamily="JetBrains Mono, monospace">
          <text x="316" y="11" textAnchor="end">
            0
          </text>
          <text x="316" y="38" textAnchor="end">
            -20
          </text>
          <text x="316" y="65" textAnchor="end">
            -40
          </text>
          <text x="316" y="94" textAnchor="end">
            -60
          </text>
        </g>
        {open && (
          <>
            <polyline
              fill="none"
              stroke="#38bdf8"
              strokeWidth="1.9"
              points={curve
                .map((v, i) => i * 2 + "," + (50 - (v * 50) / 12))
                .join(" ")}
            />
            <line
              x1={nodeX}
              x2={nodeX}
              y1={nodeY}
              y2={100}
              stroke="rgba(56, 189, 248, 0.55)"
              strokeWidth="1"
              strokeDasharray="2 2"
            />
            <circle
              cx={nodeX}
              cy={nodeY}
              r="7.5"
              fill="rgba(236, 72, 153, 0.25)"
            />
            <circle
              cx={nodeX}
              cy={nodeY}
              r="4.5"
              fill="#f472b6"
              stroke="#0b0e14"
              strokeWidth="1.4"
            >
              <title>
                {band.hz} Hz · {band.db} dB · Q {band.q}
              </title>
            </circle>
          </>
        )}
      </svg>

      <div className="ticks proFreqScale" aria-hidden="true">
        {[
          "20",
          "50",
          "100",
          "200",
          "500",
          "1k",
          "2k",
          "5k",
          "10k",
          "20kHz",
        ].map((lbl) => (
          <span key={lbl}>{lbl}</span>
        ))}
      </div>

      {open && (
        <div className="strip eqActionBar">
          <button
            aria-pressed={deck.selected === 3 && !!deck.source}
            onClick={() => play(3)}
          >
            Nghe EQ
          </button>
          <button
            aria-pressed={deck.selected === 0 && !!deck.source}
            onClick={() => play(0)}
          >
            Bypass
          </button>
          <button
            disabled={!undo.current.length}
            onClick={() => apply(undo.current.pop()!, false)}
          >
            Hoàn tác
          </button>
          <button onClick={() => apply(initial)}>Đặt lại</button>
        </div>
      )}
    </section>
  );
}
