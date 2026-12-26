import { useMemo, useState } from "react";
import type { Analysis, Metric } from "./models";

const ACOUSTIC_BANDS = [
  { name: "Sub", from: 20, to: 60, color: "rgba(214, 178, 124, 0.045)", tip: "Lực rung siêu trầm (808 sub, đáy kick)" },
  { name: "Bass", from: 60, to: 250, color: "rgba(255, 255, 255, 0.02)", tip: "Thân trầm & độ ấm nền của bản phối" },
  { name: "Low-Mid", from: 250, to: 500, color: "rgba(214, 178, 124, 0.045)", tip: "Độ dày hộp âm · Dư dễ gây đục (mud)" },
  { name: "Mid / Vocal", from: 500, to: 4000, color: "rgba(255, 255, 255, 0.02)", tip: "Độ rõ lời hát, nhạc cụ chính & transient" },
  { name: "Air", from: 4000, to: 20000, color: "rgba(214, 178, 124, 0.045)", tip: "Độ sáng, chi tiết hi-hat & không khí (air)" },
] as const;

const FREQ_TICKS = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];
const DB_TICKS = [0, -12, -24, -36, -48, -60];

function meterRatio(
  name: string,
  value: number | null,
): { pct: number; tone: "cyan" | "neutral" | "gold" | "coral" } {
  if (value == null || !Number.isFinite(value)) return { pct: 0, tone: "cyan" };
  const lower = name.toLowerCase();
  if (lower.includes("peak")) {
    const pct = Math.max(8, Math.min(100, ((value + 48) / 48) * 100));
    const tone = value >= -0.2 ? "coral" : "cyan";
    return { pct, tone };
  }
  if (lower.includes("lufs")) {
    const pct = Math.max(8, Math.min(100, ((value + 44) / 44) * 100));
    return { pct, tone: value > -7 ? "coral" : "cyan" };
  }
  if (lower.includes("rms")) {
    const pct = Math.max(8, Math.min(100, ((value + 48) / 48) * 100));
    return { pct, tone: "neutral" };
  }
  if (lower.includes("crest")) {
    const pct = Math.max(10, Math.min(100, (value / 22) * 100));
    return { pct, tone: "gold" };
  }
  return { pct: Math.max(10, Math.min(100, Math.abs(value) * 10)), tone: "cyan" };
}

function formatStudioTile(name: string, value: number | null): { title: string; formatted: string } {
  const lower = name.toLowerCase();
  if (value == null || !Number.isFinite(value)) {
    if (lower.includes("peak")) return { title: "SAMPLE PEAK", formatted: "— dBFS" };
    if (lower.includes("lufs")) return { title: "INTEGRATED", formatted: "— LUFS" };
    if (lower.includes("rms")) return { title: "RMS", formatted: "— dBFS" };
    if (lower.includes("crest")) return { title: "CREST FACTOR", formatted: "— dB" };
    return { title: name.toUpperCase(), formatted: "Không xác định" };
  }
  if (lower.includes("peak")) return { title: "SAMPLE PEAK", formatted: `${value.toFixed(1)} dBFS` };
  if (lower.includes("lufs")) return { title: "INTEGRATED", formatted: `${value.toFixed(1)} LUFS` };
  if (lower.includes("rms")) return { title: "RMS", formatted: `${value.toFixed(1)} dBFS` };
  if (lower.includes("crest")) return { title: "CREST FACTOR", formatted: `${value.toFixed(1)} dB` };
  return { title: name, formatted: String(Number(value.toFixed(2))) };
}

export function MeterBridge({
  values,
  before,
  compactLabels = false,
}: {
  values: Metric[];
  before?: Metric[];
  compactLabels?: boolean;
}) {
  const visibleValues = useMemo(() => {
    if (!compactLabels) return values;
    const findMetric = (pred: (n: string) => boolean) =>
      values.find((m) => pred(m.name.toLowerCase()));
    const peakM = findMetric((n) => n.includes("peak"));
    const lufsM = findMetric((n) => n.includes("lufs") || n.includes("integrated"));
    const rmsM = findMetric((n) => n.includes("rms"));
    let crestM = findMetric((n) => n.includes("crest"));
    if (!crestM && peakM?.value != null && rmsM?.value != null) {
      crestM = {
        name: "Crest factor (dB)",
        value: peakM.value - rmsM.value,
      };
    }
    const picked: Metric[] = [];
    for (const item of [peakM, lufsM, rmsM, crestM]) {
      if (item && !picked.includes(item)) picked.push(item);
    }
    for (const m of values) {
      if (picked.length >= 4) break;
      if (!picked.includes(m)) picked.push(m);
    }
    return picked;
  }, [compactLabels, values]);
  return (
    <dl className="metrics atelierMeterBridge">
      {visibleValues.map(({ name, value }) => {
        const a = before?.find((m) => m.name === name)?.value;
        const delta = a != null && value != null ? value - a : null;
        const bar = meterRatio(name, value);
        const studio = compactLabels ? formatStudioTile(name, value) : null;
        return (
          <div key={name} className={"meterTile " + bar.tone}>
            <dt>{studio ? studio.title : name}</dt>
            <dd>
              {studio
                ? studio.formatted
                : value == null
                  ? "Không xác định"
                  : Number(value.toFixed(4))}{" "}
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

export function StandbyInspectorShell({status}: {status: string}) {
  return <p role="status" className="spectrumFrame">{status}</p>;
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
  const H = 204;
  const padL = 16;
  const padR = 42;
  const padT = 22;
  const padB = 28;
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
    const clamped = Math.max(-96, Math.min(3, db));
    return padT + ((3 - clamped) / 99) * plotH;
  };

  const silent = !data.envelope.some(v => v > 0);
  const peakIdx = data.db.indexOf(Math.max(...data.db));
  const linePath = silent ? "" : data.db.map((db, i) =>
    (i ? "L" : "M") + hzToX(data.frequencies[i]) + "," + dbToY(db)
  ).join(" ");
  const areaPath = linePath && linePath + " L" + hzToX(maxHz) + "," + (padT + plotH) + " L" + padL + "," + (padT + plotH) + " Z";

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
  const activeBand = silent ? undefined : ACOUSTIC_BANDS.find(
    (b) => activeHz >= b.from && activeHz < b.to,
  );

  return (
    <div className="proInspector">
      <div className="spectrumFrame">
        <div className="spectrumCardHead">
          <strong>Phân tích phổ tần · Logarithmic Spectrum</strong>
          <button
            type="button"
            className="bandToggleBtn"
            aria-pressed={showBands}
            onClick={() => setShowBands((v) => !v)}
          >
            5 vùng âm học
          </button>
        </div>

        <p data-testid="welch-peak">{silent ? "Im lặng · không có đỉnh phổ" :
          "Đỉnh phổ · " + data.frequencies[peakIdx].toFixed(1) + " Hz · " + data.db[peakIdx].toFixed(1) + " dB/Hz"}</p>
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
                  stroke="rgba(255, 255, 255, 0.06)"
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
                  y={H - 8}
                  textAnchor="middle"
                  className="axisSvgTick"
                >
                  {f === 20000 ? "20kHz" : f >= 1000 ? `${f / 1000}k` : f}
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
              strokeWidth="1.95"
            />
          )}

          {!silent && data.frequencies[activeBin] != null && (
            <g aria-hidden="true">
              <line
                x1={hzToX(activeHz)}
                x2={hzToX(activeHz)}
                y1={padT}
                y2={padT + plotH}
                stroke="rgba(214, 178, 124, 0.5)"
              />
              <line
                x1={padL}
                x2={W - padR}
                y1={dbToY(activeDb)}
                y2={dbToY(activeDb)}
                stroke="rgba(214, 178, 124, 0.28)"
              />
              <circle
                cx={hzToX(activeHz)}
                cy={dbToY(activeDb)}
                r={4.6}
                fill="#f5e2c0"
                stroke="#0c0c0f"
                strokeWidth={1.6}
              />
              <g
                transform={`translate(${Math.min(W - 196, Math.max(padL + 6, hzToX(activeHz) + 8))}, ${Math.max(padT + 6, dbToY(activeDb) + 8)})`}
              >
                <rect
                  width="154"
                  height="23"
                  rx="6"
                  fill="#15151a"
                  stroke="rgba(214, 178, 124, 0.42)"
                />
                <text
                  x="77"
                  y="15"
                  textAnchor="middle"
                  fill="#f4f4f6"
                  fontSize="10.5"
                  fontFamily="ui-monospace, Consolas, monospace"
                >
                  {activeHz.toFixed(1)} Hz · {activeDb.toFixed(1)} dB/Hz
                </text>
              </g>
            </g>
          )}
        </svg>
      </div>

      <div className="waveformFrame compactEnvFrame">
        <div className="inspectorMiniHead">
          <span>Biên độ theo thời gian</span>
          <small>
            {data.start.toFixed(2)}s → {(data.start + data.duration).toFixed(2)}s
          </small>
        </div>
        <svg
          className="plot auroraWavePlot"
          viewBox="0 0 680 76"
          role="img"
          aria-label="Đỉnh tín hiệu từng vùng"
        >
          <line x1={0} x2={680} y1={38} y2={38} stroke="rgba(255, 255, 255, 0.08)" />
          {data.envelope.map((a, i) => {
            const x = ((i + 0.5) * 680) / Math.max(1, data.envelope.length);
            const h = Math.max(1, Math.min(1, a) * 32);
            const isPeak = i === peakEnvIdx && a > 0.01;
            return (
              <line
                key={i}
                x1={x}
                x2={x}
                y1={38 - h}
                y2={38 + h}
                stroke={isPeak ? "#f5e2c0" : "#d6b27c"}
                strokeWidth={isPeak ? 2.1 : 1.4}
              />
            );
          })}
          {playProgress >= 0 && playProgress <= 1 && (
            <line
              x1={playProgress * 680}
              x2={playProgress * 680}
              y1={0}
              y2={76}
              stroke="#ffffff"
              strokeWidth={1.6}
            />
          )}
        </svg>
      </div>

      <small className="welchFootNote">
        Welch · mật độ công suất theo biên độ toàn thang. Mỗi dải giữ đỉnh thật.
        Đồ thị cắt ở −96 dB/Hz. Đỉnh phổ có thể là họa âm, chưa xác định cao độ cơ bản
        hay dải cần chỉnh EQ.
      </small>
    </div>
  );
}
