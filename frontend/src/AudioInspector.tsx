import { useMemo, useState } from "react";
import type { Analysis, Metric } from "./models";

const NOTE_NAMES = ["C", "C♯", "D", "D♯", "E", "F", "F♯", "G", "G♯", "A", "A♯", "B"];

function hzToNote(hz: number): string {
  if (hz < 16 || !Number.isFinite(hz)) return "";
  const midi = 69 + 12 * Math.log2(hz / 440);
  const nearest = Math.round(midi);
  if (nearest < 12 || nearest > 127) return "";
  return NOTE_NAMES[((nearest % 12) + 12) % 12] + (Math.floor(nearest / 12) - 1);
}

const ACOUSTIC_BANDS = [
  { name: "Sub", from: 20, to: 60, color: "rgba(214, 178, 124, 0.06)", tip: "Lực rung siêu trầm (808 sub, đáy kick)" },
  { name: "Bass", from: 60, to: 250, color: "rgba(255, 255, 255, 0.03)", tip: "Thân trầm & độ ấm nền của bản phối" },
  { name: "Low-Mid", from: 250, to: 500, color: "rgba(214, 178, 124, 0.05)", tip: "Độ dày hộp âm · Dư dễ gây đục (mud)" },
  { name: "Mid / Vocal", from: 500, to: 4000, color: "rgba(255, 255, 255, 0.03)", tip: "Độ rõ lời hát, nhạc cụ chính & transient" },
  { name: "Air", from: 4000, to: 20000, color: "rgba(214, 178, 124, 0.05)", tip: "Độ sáng, chi tiết hi-hat & không khí (air)" },
] as const;

const FREQ_TICKS = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];
const DB_TICKS = [0, -24, -48, -72, -96, -120];

function meterRatio(
  name: string,
  value: number | null,
): { pct: number; tone: "emerald" | "gold" | "coral" } {
  if (value == null || !Number.isFinite(value)) return { pct: 0, tone: "emerald" };
  const lower = name.toLowerCase();
  if (lower.includes("peak")) {
    const pct = Math.max(4, Math.min(100, ((value + 60) / 60) * 100));
    const tone = value >= -0.3 ? "coral" : value >= -3 ? "gold" : "emerald";
    return { pct, tone };
  }
  if (lower.includes("lufs") || lower.includes("rms")) {
    const pct = Math.max(4, Math.min(100, ((value + 50) / 50) * 100));
    const tone = value > -7 ? "coral" : value > -12 ? "gold" : "emerald";
    return { pct, tone };
  }
  if (lower.includes("crest")) {
    const pct = Math.max(6, Math.min(100, (value / 24) * 100));
    return { pct, tone: "gold" };
  }
  return { pct: Math.max(8, Math.min(100, Math.abs(value) * 10)), tone: "emerald" };
}

export function MeterBridge({
  values,
  before,
}: {
  values: Metric[];
  before?: Metric[];
}) {
  return (
    <dl className="metrics atelierMeterBridge">
      {values.map(({ name, value }) => {
        const a = before?.find((m) => m.name === name)?.value;
        const delta = a != null && value != null ? value - a : null;
        const bar = meterRatio(name, value);
        return (
          <div key={name} className={"meterTile " + bar.tone}>
            <dt>{name}</dt>
            <dd>
              {value == null ? "Không xác định" : Number(value.toFixed(4))}{" "}
              {delta != null && (
                <small className={delta > 0 ? "deltaUp" : delta < 0 ? "deltaDown" : ""}>
                  · Δ {delta.toFixed(3)}
                </small>
              )}
            </dd>
            <span className="meterBarTrack" aria-hidden="true">
              <span
                className={"meterBarFill " + bar.tone}
                style={{ width: `${bar.pct}%` }}
              />
            </span>
          </div>
        );
      })}
    </dl>
  );
}

// Standby Mastering Inspector Shell shown on Left Column before uploading WAV
export function StandbyInspectorShell() {
  return (
    <div className="standbyInspector" aria-hidden="true">
      <div className="standbyMetricsGrid">
        {[
          ["PEAK METER", "— dBFS", "emerald", 62],
          ["INTEGRATED", "— LUFS", "emerald", 54],
          ["RMS ENERGY", "— dBFS", "neutral", 44],
          ["CREST FACTOR", "— dB", "gold", 70],
        ].map(([label, val, tone, pct]) => (
          <div className="standbyTile" key={String(label)}>
            <small>{label}</small>
            <strong>{val}</strong>
            <span className="meterBarTrack">
              <span
                className={"meterBarFill " + tone}
                style={{ width: `${pct}%`, opacity: 0.45 }}
              />
            </span>
          </div>
        ))}
      </div>
      <div className="spectrumFrame standbySpectrumCard">
        <div className="spectrumCardHead">
          <strong>Phân tích phổ tần · Logarithmic Spectrum</strong>
          <small>20 Hz – 20 kHz</small>
        </div>
        <div className="zoneTabsBar">
          {["Sub", "Bass", "Low-Mid", "Vocal Mid", "Air"].map((z) => (
            <span key={z}>{z}</span>
          ))}
        </div>
        <svg viewBox="0 0 640 165" className="auroraSpectrumPlot">
          <defs>
            <linearGradient id="standbyGold" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#d6b27c" stopOpacity="0.22" />
              <stop offset="100%" stopColor="#d6b27c" stopOpacity="0" />
            </linearGradient>
          </defs>
          {[24, 58, 92, 126].map((y) => (
            <line
              key={y}
              x1="12"
              x2="604"
              y1={y}
              y2={y}
              stroke="rgba(255,255,255,0.055)"
            />
          ))}
          {[70, 150, 240, 330, 420, 510, 585].map((x) => (
            <line
              key={x}
              x1={x}
              x2={x}
              y1="14"
              y2="140"
              stroke="rgba(255,255,255,0.045)"
            />
          ))}
          <path
            d="M 12 128 Q 95 72, 165 88 T 310 76 T 455 84 T 604 118 L 604 140 L 12 140 Z"
            fill="url(#standbyGold)"
          />
          <path
            d="M 12 128 Q 95 72, 165 88 T 310 76 T 455 84 T 604 118"
            fill="none"
            stroke="rgba(214, 178, 124, 0.5)"
            strokeWidth="1.6"
          />
          {["20", "50", "100", "200", "500", "1k", "2k", "5k", "10k", "20kHz"].map(
            (lbl, idx) => (
              <text
                key={lbl}
                x={20 + idx * 63}
                y="156"
                fill="#6e6e78"
                fontSize="10"
              >
                {lbl}
              </text>
            ),
          )}
        </svg>
      </div>
    </div>
  );
}

export function AudioCharts({
  data,
  playProgress = -1,
}: {
  data: Analysis;
  playProgress?: number;
}) {
  const [showBands, setShowBands] = useState(true);
  const [hoverIdx, setHoverIdx] = useState<number | null>(null);

  const minHz = Math.max(20, data.frequencies[0] || 20);
  const maxHz = Math.max(2000, data.frequencies.at(-1) || 20000);
  const logMin = Math.log10(minHz);
  const logSpan = Math.max(0.001, Math.log10(maxHz) - logMin);

  const W = 680;
  const H = 196;
  const padL = 16;
  const padR = 38;
  const padT = 26;
  const padB = 26;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;

  const hzToX = (hz: number) =>
    padL +
    Math.max(
      0,
      Math.min(
        1,
        (Math.log10(Math.max(minHz, Math.min(maxHz, hz))) - logMin) / logSpan,
      ),
    ) *
      plotW;

  const dbToY = (db: number) => {
    const clamped = Math.max(-130, Math.min(3, db));
    return padT + ((3 - clamped) / 133) * plotH;
  };

  const { linePath, areaPath, peakIdx } = useMemo(() => {
    if (!data.db.length) return { linePath: "", areaPath: "", peakIdx: 0 };
    let best = 0;
    const coords = data.db.map((v, i) => {
      if (v > data.db[best]) best = i;
      const hz = data.frequencies[i] ?? minHz;
      const x =
        data.frequencies.length === data.db.length
          ? hzToX(hz)
          : padL + (i * plotW) / Math.max(1, data.db.length - 1);
      const y = dbToY(v);
      return [x, y] as const;
    });
    const line = coords
      .map(([x, y], i) => `${i === 0 ? "M" : "L"}${x.toFixed(1)},${y.toFixed(1)}`)
      .join(" ");
    const area =
      `${line} L${coords.at(-1)![0].toFixed(1)},${(padT + plotH).toFixed(1)} ` +
      `L${coords[0][0].toFixed(1)},${(padT + plotH).toFixed(1)} Z`;
    return { linePath: line, areaPath: area, peakIdx: best };
  }, [data.db, data.frequencies]);

  const peakEnvIdx = useMemo(() => {
    let best = 0;
    for (let i = 1; i < data.envelope.length; i++) {
      if (data.envelope[i] > data.envelope[best]) best = i;
    }
    return best;
  }, [data.envelope]);

  const activeBin = hoverIdx ?? peakIdx;
  const activeHz = data.frequencies[activeBin] ?? 0;
  const activeDb = data.db[activeBin] ?? -160;
  const activeBand = ACOUSTIC_BANDS.find(
    (b) => activeHz >= b.from && activeHz < b.to,
  );

  return (
    <div className="proInspector">
      <div className="inspectorSectionHead">
        <h3>Biên độ theo thời gian</h3>
        <small>
          {data.start.toFixed(2)}s → {(data.start + data.duration).toFixed(2)}s
        </small>
      </div>
      <div className="waveformFrame">
        <svg
          className="plot auroraWavePlot"
          viewBox="0 0 680 108"
          role="img"
          aria-label="Đỉnh tín hiệu từng vùng"
        >
          {[20, 54, 88].map((y) => (
            <line
              key={y}
              x1={0}
              x2={680}
              y1={y}
              y2={y}
              stroke="rgba(255, 255, 255, 0.06)"
            />
          ))}
          {data.envelope.map((a, i) => {
            const x = ((i + 0.5) * 680) / Math.max(1, data.envelope.length);
            const h = Math.max(1, Math.min(1, a) * 46);
            const isPeak = i === peakEnvIdx && a > 0.01;
            return (
              <line
                key={i}
                x1={x}
                x2={x}
                y1={54 - h}
                y2={54 + h}
                stroke={isPeak ? "#f5e2c0" : "#d6b27c"}
                strokeWidth={isPeak ? 2.2 : 1.5}
              />
            );
          })}
          {playProgress >= 0 && playProgress <= 1 && (
            <line
              x1={playProgress * 680}
              x2={playProgress * 680}
              y1={0}
              y2={108}
              stroke="#ffffff"
              strokeWidth={1.6}
            />
          )}
        </svg>
      </div>

      <div className="inspectorSectionHead">
        <h3>Phổ công suất</h3>
        <button
          type="button"
          className="bandToggleBtn"
          aria-pressed={showBands}
          onClick={() => setShowBands((v) => !v)}
        >
          5 vùng âm học
        </button>
      </div>

      <div className="spectrumFrame">
        {showBands && (
          <div className="zoneTabsBar" aria-hidden="true">
            {ACOUSTIC_BANDS.map((b) => (
              <span
                key={b.name}
                className={activeBand?.name === b.name ? "activeZone" : ""}
              >
                {b.name}
              </span>
            ))}
          </div>
        )}
        <svg
          className="plot auroraSpectrumPlot"
          viewBox={`0 0 ${W} ${H}`}
          role="img"
          aria-label="Phổ Welch"
          onPointerMove={(e) => {
            if (!data.frequencies.length) return;
            const rect = e.currentTarget.getBoundingClientRect();
            const svgX = ((e.clientX - rect.left) / rect.width) * W;
            const norm = Math.max(0, Math.min(1, (svgX - padL) / plotW));
            const targetHz = Math.pow(10, logMin + norm * logSpan);
            let nearest = 0;
            let bestDiff = Infinity;
            for (let i = 0; i < data.frequencies.length; i++) {
              const diff = Math.abs(data.frequencies[i] - targetHz);
              if (diff < bestDiff) {
                bestDiff = diff;
                nearest = i;
              }
            }
            setHoverIdx(nearest);
          }}
          onPointerLeave={() => setHoverIdx(null)}
        >
          <defs>
            <linearGradient id="atelierWelchGold" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#e8cb9a" stopOpacity="0.38" />
              <stop offset="65%" stopColor="#d6b27c" stopOpacity="0.11" />
              <stop offset="100%" stopColor="#d6b27c" stopOpacity="0" />
            </linearGradient>
          </defs>

          {showBands &&
            ACOUSTIC_BANDS.map((b) => {
              const x1 = hzToX(b.from);
              const x2 = hzToX(Math.min(maxHz, b.to));
              if (x2 <= x1 + 4) return null;
              return (
                <rect
                  key={b.name}
                  x={x1}
                  y={padT}
                  width={x2 - x1}
                  height={plotH}
                  fill={b.color}
                />
              );
            })}

          {DB_TICKS.map((db) => {
            const y = dbToY(db);
            return (
              <g key={db} aria-hidden="true">
                <line
                  x1={padL}
                  x2={W - padR}
                  y1={y}
                  y2={y}
                  stroke="rgba(255, 255, 255, 0.065)"
                />
                <text
                  x={W - 6}
                  y={y + 3.5}
                  textAnchor="end"
                  className="axisSvgTick"
                >
                  {db}
                </text>
              </g>
            );
          })}

          {FREQ_TICKS.filter((f) => f >= minHz && f <= maxHz).map((f) => {
            const x = hzToX(f);
            return (
              <g key={f} aria-hidden="true">
                <line
                  x1={x}
                  x2={x}
                  y1={padT}
                  y2={padT + plotH}
                  stroke="rgba(255, 255, 255, 0.05)"
                />
                <text
                  x={x}
                  y={H - 7}
                  textAnchor="middle"
                  className="axisSvgTick"
                >
                  {f >= 1000 ? `${f / 1000}k` : f}
                </text>
              </g>
            );
          })}

          {areaPath && <path d={areaPath} fill="url(#atelierWelchGold)" />}
          {linePath && (
            <path
              d={linePath}
              fill="none"
              stroke="#e5c592"
              strokeWidth="1.9"
            />
          )}

          {data.frequencies[activeBin] != null && (
            <g aria-hidden="true">
              <line
                x1={hzToX(activeHz)}
                x2={hzToX(activeHz)}
                y1={padT}
                y2={padT + plotH}
                stroke="rgba(214, 178, 124, 0.45)"
              />
              <line
                x1={padL}
                x2={W - padR}
                y1={dbToY(activeDb)}
                y2={dbToY(activeDb)}
                stroke="rgba(214, 178, 124, 0.25)"
              />
              <circle
                cx={hzToX(activeHz)}
                cy={dbToY(activeDb)}
                r={4.5}
                fill="#f5e2c0"
                stroke="#0c0c0f"
                strokeWidth={1.6}
              />
              <g
                transform={`translate(${Math.min(W - 196, Math.max(padL + 6, hzToX(activeHz) + 8))}, ${Math.max(padT + 6, dbToY(activeDb) - 14)})`}
              >
                <rect
                  width="152"
                  height="22"
                  rx="5"
                  fill="#121216"
                  stroke="rgba(214, 178, 124, 0.4)"
                />
                <text
                  x="76"
                  y="14.5"
                  textAnchor="middle"
                  fill="#f4f4f6"
                  fontSize="10.5"
                  fontFamily="monospace"
                >
                  {activeHz >= 1000
                    ? `${(activeHz / 1000).toFixed(2)}kHz`
                    : `${Math.round(activeHz)} Hz`}
                  {hzToNote(activeHz) ? ` · ${hzToNote(activeHz)}` : ""} ·{" "}
                  {activeDb.toFixed(1)} dB
                </text>
              </g>
            </g>
          )}
        </svg>
      </div>

      <small>
        Welch · các bin chọn theo khoảng cách log đến {data.frequencies.at(-1)}{" "}
        Hz, sàn −160 dB. Tỷ lệ năng lượng không chỉ định dải cần chỉnh EQ.
      </small>
    </div>
  );
}
