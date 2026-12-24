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
  { name: "Sub", from: 20, to: 60, color: "rgba(182, 142, 255, 0.13)", tip: "Lực rung siêu trầm (808 sub, đáy kick)" },
  { name: "Bass", from: 60, to: 250, color: "rgba(130, 140, 255, 0.11)", tip: "Thân trầm & độ ấm nền của bản phối" },
  { name: "Low-Mid", from: 250, to: 500, color: "rgba(255, 176, 124, 0.11)", tip: "Độ dày hộp âm · Dư dễ gây đục (mud)" },
  { name: "Mid / Vocal", from: 500, to: 4000, color: "rgba(92, 225, 255, 0.10)", tip: "Độ rõ lời hát, nhạc cụ chính & transient" },
  { name: "Air", from: 4000, to: 20000, color: "rgba(94, 240, 196, 0.10)", tip: "Độ sáng, chi tiết hi-hat & không khí (air)" },
] as const;

const FREQ_TICKS = [20, 50, 100, 250, 500, 1000, 2000, 5000, 10000, 20000];
const DB_TICKS = [0, -24, -48, -72, -96, -120];

function meterRatio(name: string, value: number | null): { pct: number; tone: "safe" | "warm" | "hot" } {
  if (value == null || !Number.isFinite(value)) return { pct: 0, tone: "safe" };
  const lower = name.toLowerCase();
  if (lower.includes("peak")) {
    const pct = Math.max(4, Math.min(100, ((value + 60) / 60) * 100));
    const tone = value >= -0.3 ? "hot" : value >= -3 ? "warm" : "safe";
    return { pct, tone };
  }
  if (lower.includes("lufs") || lower.includes("rms")) {
    const pct = Math.max(4, Math.min(100, ((value + 50) / 50) * 100));
    const tone = value > -7 ? "hot" : value > -12 ? "warm" : "safe";
    return { pct, tone };
  }
  if (lower.includes("crest")) {
    const pct = Math.max(6, Math.min(100, (value / 24) * 100));
    return { pct, tone: value < 5 ? "warm" : "safe" };
  }
  return { pct: Math.max(8, Math.min(100, Math.abs(value) * 10)), tone: "safe" };
}

export function MeterBridge({
  values,
  before,
}: {
  values: Metric[];
  before?: Metric[];
}) {
  return (
    <dl className="metrics auroraMeterBridge">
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
  const H = 190;
  const padL = 42;
  const padR = 14;
  const padT = 22;
  const padB = 26;
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;

  const hzToX = (hz: number) =>
    padL +
    Math.max(
      0,
      Math.min(1, (Math.log10(Math.max(minHz, Math.min(maxHz, hz))) - logMin) / logSpan),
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
      const x = data.frequencies.length === data.db.length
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
          {data.start.toFixed(2)}s → {(data.start + data.duration).toFixed(2)}s ·
          Đỉnh vùng tại{" "}
          {(
            data.start +
            ((peakEnvIdx + 0.5) / Math.max(1, data.envelope.length)) *
              data.duration
          ).toFixed(2)}
          s
        </small>
      </div>
      <div className="waveformFrame">
        <svg
          className="plot auroraWavePlot"
          viewBox="0 0 680 116"
          role="img"
          aria-label="Đỉnh tín hiệu từng vùng"
        >
          <defs>
            <linearGradient id="envGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#66e5ff" />
              <stop offset="50%" stopColor="#c29eff" />
              <stop offset="100%" stopColor="#66e5ff" />
            </linearGradient>
          </defs>
          {[22, 58, 94].map((y) => (
            <line
              key={y}
              x1={0}
              x2={680}
              y1={y}
              y2={y}
              stroke="rgba(122, 160, 220, 0.16)"
              strokeDasharray={y === 58 ? undefined : "3 4"}
            />
          ))}
          {data.envelope.map((a, i) => {
            const x = ((i + 0.5) * 680) / Math.max(1, data.envelope.length);
            const h = Math.max(1, Math.min(1, a) * 50);
            const isPeak = i === peakEnvIdx && a > 0.01;
            return (
              <line
                key={i}
                x1={x}
                x2={x}
                y1={58 - h}
                y2={58 + h}
                stroke={isPeak ? "#ffb07c" : "url(#envGrad)"}
                strokeWidth={isPeak ? 2.6 : 1.8}
              />
            );
          })}
          {playProgress >= 0 && playProgress <= 1 && (
            <line
              x1={playProgress * 680}
              x2={playProgress * 680}
              y1={0}
              y2={116}
              stroke="#ffffff"
              strokeWidth={2}
            />
          )}
        </svg>
      </div>

      <div className="inspectorSectionHead">
        <h3>Phổ công suất</h3>
        <div className="spectrumControls">
          <span className="spectrumReadout" aria-hidden="true">
            {hoverIdx !== null ? "Con trỏ: " : "Đỉnh phổ: "}
            <b>
              {activeHz >= 1000
                ? `${(activeHz / 1000).toFixed(2)} kHz`
                : `${Math.round(activeHz)} Hz`}
            </b>
            {hzToNote(activeHz) ? ` (${hzToNote(activeHz)})` : ""} ·{" "}
            {activeDb.toFixed(1)} dB
            {activeBand ? ` · ${activeBand.name}` : ""}
          </span>
          <button
            type="button"
            className="bandToggleBtn"
            aria-pressed={showBands}
            onClick={() => setShowBands((v) => !v)}
          >
            5 vùng âm học
          </button>
        </div>
      </div>

      <div className="spectrumFrame">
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
            <linearGradient id="welchFill" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#5ef0c4" stopOpacity="0.42" />
              <stop offset="55%" stopColor="#5ce1ff" stopOpacity="0.16" />
              <stop offset="100%" stopColor="#5ce1ff" stopOpacity="0.01" />
            </linearGradient>
          </defs>

          {showBands &&
            ACOUSTIC_BANDS.map((b) => {
              const x1 = hzToX(b.from);
              const x2 = hzToX(Math.min(maxHz, b.to));
              if (x2 <= x1 + 4) return null;
              return (
                <g key={b.name} aria-hidden="true">
                  <rect
                    x={x1}
                    y={padT}
                    width={x2 - x1}
                    height={plotH}
                    fill={b.color}
                  />
                  <text
                    x={(x1 + x2) / 2}
                    y={padT - 6}
                    textAnchor="middle"
                    className="bandSvgLabel"
                  >
                    {b.name}
                  </text>
                </g>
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
                  stroke="rgba(122, 160, 218, 0.16)"
                />
                <text
                  x={padL - 6}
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
                  stroke="rgba(122, 160, 218, 0.14)"
                  strokeDasharray="2 4"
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

          {areaPath && <path d={areaPath} fill="url(#welchFill)" />}
          {linePath && (
            <path
              d={linePath}
              fill="none"
              stroke="#5ef0c4"
              strokeWidth="2"
            />
          )}

          {data.frequencies[activeBin] != null && (
            <g aria-hidden="true">
              <line
                x1={hzToX(activeHz)}
                x2={hzToX(activeHz)}
                y1={padT}
                y2={padT + plotH}
                stroke="rgba(255, 255, 255, 0.45)"
                strokeDasharray="3 3"
              />
              <circle
                cx={hzToX(activeHz)}
                cy={dbToY(activeDb)}
                r={4.2}
                fill="#ffb07c"
                stroke="#0c1322"
                strokeWidth={1.5}
              />
            </g>
          )}
        </svg>
        {showBands && activeBand && (
          <small className="bandTipBar" aria-hidden="true">
            <b>{activeBand.name}</b>: {activeBand.tip}
          </small>
        )}
      </div>

      <small>
        Welch · các bin chọn theo khoảng cách log đến {data.frequencies.at(-1)}{" "}
        Hz, sàn −160 dB. Tỷ lệ năng lượng không chỉ định dải cần chỉnh EQ.
      </small>
    </div>
  );
}
