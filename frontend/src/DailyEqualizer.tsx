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
    const cp1y = Math.max(8, Math.min(138, p1[1] + (p2[1] - p0[1]) / 6));
    const cp2x = p2[0] - (p3[0] - p1[0]) / 6;
    const cp2y = Math.max(8, Math.min(138, p2[1] - (p3[1] - p1[1]) / 6));
    d += ` C${cp1x.toFixed(1)} ${cp1y.toFixed(1)}, ${cp2x.toFixed(1)} ${cp2y.toFixed(1)}, ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`;
  }
  return d;
}

const W = 720;
const H = 152;
const PAD_L = 14;
const PAD_R = 40;
const PAD_T = 14;
const PAD_B = 22;
const PLOT_W = W - PAD_L - PAD_R;
const PLOT_H = H - PAD_T - PAD_B;

const FREQ_MARKS = [
  [20, "20"],
  [50, "50"],
  [100, "100"],
  [250, "250"],
  [500, "500"],
  [1000, "1k"],
  [2500, "2.5k"],
  [5000, "5k"],
  [10000, "10k"],
  [20000, "20k"],
] as const;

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

  const logMin = Math.log10(20);
  const logMax = Math.log10(Math.max(2000, deck.nyquist));
  const hzToX = (hz: number) =>
    PAD_L +
    clamp((Math.log10(Math.max(20, hz)) - logMin) / (logMax - logMin), 0, 1) *
      PLOT_W;

  function drag(e: React.PointerEvent<SVGSVGElement>) {
    if (!open || !e.currentTarget.hasPointerCapture(e.pointerId)) return;
    const r = e.currentTarget.getBoundingClientRect();
    const normX = clamp((e.clientX - r.left) / r.width, 0, 1);
    const normY = clamp((e.clientY - r.top) / r.height, 0, 1);
    apply(
      {
        ...band,
        hz: Math.round(20 * Math.pow(deck.nyquist / 20, normX)),
        db: Math.round(clamp(12 - 24 * normY, -12, 12) * 10) / 10,
      },
      false,
    );
  }

  const stride = Math.max(1, Math.floor(trial.spectrum.length / 36));
  const sampled: [number, number][] = [];
  for (let i = 0; i < trial.spectrum.length; i += stride) {
    const end = Math.min(trial.spectrum.length, i + stride);
    let avg = 0;
    for (let j = i; j < end; j++) avg += trial.spectrum[j];
    avg /= end - i;
    const x = PAD_L + (i / Math.max(1, trial.spectrum.length - 1)) * PLOT_W;
    const y = PAD_T + clamp((-avg) / 72, 0.05, 0.96) * PLOT_H;
    sampled.push([x, y]);
  }
  if (sampled.length && sampled[sampled.length - 1][0] < PAD_L + PLOT_W - 2) {
    const lastV = trial.spectrum[trial.spectrum.length - 1] ?? -60;
    sampled.push([
      PAD_L + PLOT_W,
      PAD_T + clamp((-lastV) / 72, 0.05, 0.96) * PLOT_H,
    ]);
  }

  const smoothLine = smoothSpectrumPath(sampled);
  const smoothArea = smoothLine
    ? `${smoothLine} L${(PAD_L + PLOT_W).toFixed(1)} ${(PAD_T + PLOT_H).toFixed(1)} L${PAD_L} ${(PAD_T + PLOT_H).toFixed(1)} Z`
    : "";

  const midY = PAD_T + PLOT_H * 0.5;
  const nodeX = hzToX(band.hz);
  const nodeY = midY - (band.db / 12) * (PLOT_H * 0.44);

  return (
    <section className="eq calmStageCard calmSpectrumCard">
      <div className="calmSpectrumHead">
        <div className="calmSpectrumHeadLeft">
          <h2>Phân tích phổ tần · Spectrum Analyzer</h2>
          <div className="strip calmEqInputs">
            {(["hz", "db", "q"] as const).map((k, i) => (
              <label key={k} className="calmCompactInputPill">
                <span>{["Hz", "dB", "Q"][i]}</span>
                <input
                  disabled={!open}
                  type="number"
                  min={[20, -12, 0.1][i]}
                  max={[deck.nyquist, 12, 12][i]}
                  step={i ? 0.1 : 1}
                  key={String(open) + band[k]}
                  defaultValue={open ? band[k] : ""}
                  placeholder={["2500", "-6.0", "1.0"][i]}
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
          </div>
        </div>

        <div className="calmSpectrumHeadRight">
          {open ? (
            <div className="strip calmEqActions">
              <button
                type="button"
                className="calmTinyBtn"
                aria-pressed={deck.selected === 3 && !!deck.source}
                onClick={() => play(3)}
              >
                Nghe EQ
              </button>
              <button
                type="button"
                className="calmTinyBtn"
                aria-pressed={deck.selected === 0 && !!deck.source}
                onClick={() => play(0)}
              >
                Bypass
              </button>
              <button
                type="button"
                className="calmTinyBtn"
                disabled={!undo.current.length}
                onClick={() => apply(undo.current.pop()!, false)}
              >
                Hoàn tác
              </button>
              <button
                type="button"
                className="calmTinyBtn"
                onClick={() => apply(initial)}
              >
                Đặt lại
              </button>
            </div>
          ) : (
            <span className="calmAbxLockPill">Ẩn (ABX)</span>
          )}
        </div>
      </div>

      <svg
        aria-label="Phổ tần số của A"
        viewBox={`0 0 ${W} ${H}`}
        className={"calmSpectrumSvg" + (open ? " isUnlocked" : " isBlind")}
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
          <linearGradient id="calmEqFill" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#a78bfa" stopOpacity="0.22" />
            <stop offset="100%" stopColor="#38bdf8" stopOpacity="0" />
          </linearGradient>
        </defs>

        {/* Horizontal dB gridlines with clean right-side labels */}
        {[
          [0, PAD_T + 2],
          [-20, PAD_T + PLOT_H * 0.34],
          [-40, PAD_T + PLOT_H * 0.67],
          [-60, PAD_T + PLOT_H],
        ].map(([db, y]) => (
          <g key={db}>
            <line
              x1={PAD_L}
              x2={PAD_L + PLOT_W}
              y1={y}
              y2={y}
              stroke="rgba(255,255,255,0.055)"
              strokeWidth="1"
            />
            <text
              x={W - 6}
              y={y + 3}
              textAnchor="end"
              fill="#667085"
              fontSize="9.5"
              fontFamily="JetBrains Mono, monospace"
            >
              {db}
            </text>
          </g>
        ))}

        {/* Vertical Frequency ticks */}
        {FREQ_MARKS.filter(([hz]) => hz <= deck.nyquist * 0.98).map(([hz, lbl]) => {
          const x = hzToX(hz);
          const isFocus = hz === 2500;
          return (
            <g key={hz}>
              <line
                x1={x}
                x2={x}
                y1={PAD_T}
                y2={PAD_T + PLOT_H}
                stroke={
                  isFocus
                    ? "rgba(167, 139, 250, 0.18)"
                    : "rgba(255,255,255,0.035)"
                }
                strokeWidth="1"
              />
              <text
                x={x}
                y={H - 5}
                textAnchor="middle"
                fill={isFocus ? "#e5c17a" : "#667085"}
                fontSize="9.5"
                fontFamily="JetBrains Mono, monospace"
              >
                {lbl}
              </text>
            </g>
          );
        })}

        {/* Baseline 0dB EQ reference */}
        <line
          x1={PAD_L}
          x2={PAD_L + PLOT_W}
          y1={midY}
          y2={midY}
          stroke="rgba(56, 189, 248, 0.35)"
          strokeWidth="1"
        />

        {/* Real spectrum trace */}
        {smoothArea && (
          <path fill="url(#calmEqFill)" stroke="none" d={smoothArea} />
        )}
        {smoothLine && (
          <path
            fill="none"
            stroke="rgba(56, 189, 248, 0.55)"
            strokeWidth="1.35"
            d={smoothLine}
          />
        )}

        {/* Interactive Bell EQ Curve when revealed */}
        {open && curve.length > 0 && (
          <g className="calmEqCurveGroup">
            <polyline
              fill="none"
              stroke="#a78bfa"
              strokeWidth="2"
              points={curve
                .map((v, i) => {
                  const x =
                    PAD_L + (i / Math.max(1, curve.length - 1)) * PLOT_W;
                  const y = midY - (v / 12) * (PLOT_H * 0.44);
                  return `${x.toFixed(1)},${y.toFixed(1)}`;
                })
                .join(" ")}
            />
            <line
              x1={nodeX}
              x2={nodeX}
              y1={nodeY}
              y2={PAD_T + PLOT_H}
              stroke="rgba(167, 139, 250, 0.42)"
              strokeWidth="1"
              strokeDasharray="3 3"
            />
            <circle
              cx={nodeX}
              cy={nodeY}
              r="7"
              fill="rgba(167, 139, 250, 0.24)"
            />
            <circle
              cx={nodeX}
              cy={nodeY}
              r="4"
              fill="#d8b4fe"
              stroke="#0a0c10"
              strokeWidth="1.5"
            >
              <title>
                {band.hz} Hz · {band.db} dB · Q {band.q}
              </title>
            </circle>
          </g>
        )}
      </svg>
    </section>
  );
}
