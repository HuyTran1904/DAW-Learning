import { useMemo, useState } from "react";
import type { Analysis, Metric } from "./models";

const ACOUSTIC_BANDS = [
  { name: "Sub", from: 20, to: 60, color: "rgba(56, 189, 248, 0.035)", tip: "Lực rung siêu trầm (808 sub, đáy kick)" },
  { name: "Bass", from: 60, to: 250, color: "rgba(255, 255, 255, 0.012)", tip: "Thân trầm & độ ấm nền của bản phối" },
  { name: "Low-Mid", from: 250, to: 500, color: "rgba(167, 139, 250, 0.035)", tip: "Độ dày hộp âm · Dư dễ gây đục (mud)" },
  { name: "Mid / Vocal", from: 500, to: 4000, color: "rgba(255, 255, 255, 0.012)", tip: "Độ rõ lời hát, nhạc cụ chính & transient" },
  { name: "High", from: 4000, to: 20000, color: "rgba(229, 193, 122, 0.03)", tip: "Độ sáng, chi tiết hi-hat & không khí (air)" },
] as const;

const FREQ_TICKS = [20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 20000];
const DB_TICKS = [0, -12, -24, -36, -48, -60];

function meterRatio(
  name: string,
  value: number | null,
): { pct: number; tone: "safe" | "warn" | "clip" | "neutral" } {
  if (value == null || !Number.isFinite(value)) return { pct: 0, tone: "neutral" };
  const lower = name.toLowerCase();
  if (lower.includes("peak")) {
    const pct = Math.max(8, Math.min(100, ((value + 48) / 48) * 100));
    const tone = value >= -0.3 ? "clip" : value >= -2.5 ? "warn" : "safe";
    return { pct, tone };
  }
  if (lower.includes("lufs")) {
    const pct = Math.max(8, Math.min(100, ((value + 44) / 44) * 100));
    const tone = value > -7 ? "clip" : value > -10 ? "warn" : "safe";
    return { pct, tone };
  }
  if (lower.includes("rms")) {
    const pct = Math.max(8, Math.min(100, ((value + 48) / 48) * 100));
    return { pct, tone: "safe" };
  }
  if (lower.includes("crest")) {
    const pct = Math.max(10, Math.min(100, (value / 22) * 100));
    const tone = value < 5 ? "warn" : "safe";
    return { pct, tone };
  }
  if (lower.includes("correl") || lower.includes("phase")) {
    const pct = Math.max(4, Math.min(100, ((value + 1) / 2) * 100));
    const tone = value < 0 ? "clip" : value < 0.25 ? "warn" : "safe";
    return { pct, tone };
  }
  return { pct: Math.max(10, Math.min(100, Math.abs(value) * 10)), tone: "safe" };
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

export function StandbyInspectorShell({
  status,
  showReference = false,
}: {
  status: string;
  showReference?: boolean;
}) {
  const standbyMeters = [
    { label: "INTEGRATED", val: "— LUFS", pct: 0, tone: "neutral" },
    { label: "SAMPLE PEAK", val: "— dBFS", pct: 0, tone: "neutral" },
    { label: "DYNAMIC RANGE", val: "— dB", pct: 0, tone: "neutral" },
    { label: "PHASE CORRELATION", val: "—", pct: 0, tone: "neutral" },
  ];
  return (
    <div className="proInspector calmStandbyInspector">
      <div className="spectrumFrame">
        <div className="spectrumCardHead">
          <strong>Phổ tần logarit · Spectrum EQ</strong>
          <span className="standbyReadyChip studioMono">
            {showReference ? "Đường tham chiếu −4.5 dB/oct" : "20 Hz – 20 kHz · Chờ tín hiệu"}
          </span>
        </div>
        <div className="zoneTabsBar" aria-hidden="true">
          {ACOUSTIC_BANDS.map((b) => (
            <span key={b.name}>{b.name}</span>
          ))}
        </div>
        <svg
          className="standbySpectrumSvg"
          viewBox="0 0 680 210"
          aria-hidden="true"
        >
          <defs>
            <linearGradient id="standbyCalmGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#38bdf8" stopOpacity="0.16" />
              <stop offset="100%" stopColor="#38bdf8" stopOpacity="0" />
            </linearGradient>
          </defs>
          {[26, 62, 98, 134, 170].map((y, idx) => (
            <g key={y}>
              <line
                x1="16"
                x2="638"
                y1={y}
                y2={y}
                stroke="rgba(255,255,255,0.05)"
              />
              <text x="672" y={y + 3} textAnchor="end" className="axisSvgTick">
                {[-6, -18, -30, -42, -54][idx]}
              </text>
            </g>
          ))}
          {[16, 110, 210, 320, 440, 550, 638].map((x, idx) => (
            <g key={x}>
              <line
                x1={x}
                x2={x}
                y1="18"
                y2="182"
                stroke="rgba(255,255,255,0.04)"
              />
              <text x={x} y="198" textAnchor="middle" className="axisSvgTick">
                {["20", "60", "200", "500", "2k", "8k", "20kHz"][idx]}
              </text>
            </g>
          ))}
          {showReference ? (
            <path
              d="M16 74 L638 148"
              fill="none"
              stroke="rgba(229, 193, 122, 0.7)"
              strokeWidth="1.6"
              strokeDasharray="5 4"
            />
          ) : (
            <>
              <path
                d="M16 154 C90 134, 145 122, 220 130 C305 138, 375 112, 455 120 C535 128, 595 142, 638 164 L638 182 L16 182 Z"
                fill="url(#standbyCalmGrad)"
              />
              <path
                d="M16 154 C90 134, 145 122, 220 130 C305 138, 375 112, 455 120 C535 128, 595 142, 638 164"
                fill="none"
                stroke="rgba(56, 189, 248, 0.42)"
                strokeWidth="1.4"
                strokeDasharray="4 4"
              />
            </>
          )}
        </svg>
        <p role="status" className="standbyStatusNote">
          <span>{status}</span>
          <span className="studioMono">Welch FFT · 100% cục bộ</span>
        </p>
      </div>

      <div className="waveformFrame compactEnvFrame standbyWaveFrame" aria-hidden="true">
        <div className="inspectorMiniHead">
          <span>Waveform · Biên độ theo thời gian</span>
          <small className="studioMono">00:00.0 → 00:00.0</small>
        </div>
        <svg className="plot auroraWavePlot" viewBox="0 0 680 62">
          <line x1={0} x2={680} y1={31} y2={31} stroke="rgba(255,255,255,0.08)" />
        </svg>
      </div>

      <dl className="metrics atelierMeterBridge standbyMetersGrid" aria-hidden="true">
        {standbyMeters.map((m) => (
          <div key={m.label} className={"meterTile " + m.tone}>
            <dt>{m.label}</dt>
            <dd>{m.val}</dd>
            <span className="meterBarTrack">
              <span
                className={"meterBarFill " + m.tone}
                style={{ width: `${m.pct}%` }}
              />
            </span>
          </div>
        ))}
      </dl>
    </div>
  );
}

export function AudioCharts({
  data,
  playProgress = -1,
  showReference = false,
}: {
  data: Analysis;
  playProgress?: number;
  showReference?: boolean;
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
              <stop offset="0%" stopColor="#38bdf8" stopOpacity="0.28" />
              <stop offset="65%" stopColor="#a78bfa" stopOpacity="0.08" />
              <stop offset="100%" stopColor="#38bdf8" stopOpacity="0" />
            </linearGradient>
            <linearGradient id="proWelchStroke" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0%" stopColor="#38bdf8" />
              <stop offset="55%" stopColor="#a78bfa" />
              <stop offset="100%" stopColor="#e5c17a" />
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
              stroke="url(#proWelchStroke)"
              strokeWidth="1.9"
            />
          )}
          {showReference && (
            <path
              d={`M${padL},${dbToY(-24)} L${W - padR},${dbToY(-52)}`}
              fill="none"
              stroke="rgba(229, 193, 122, 0.72)"
              strokeWidth="1.5"
              strokeDasharray="5 4"
            />
          )}

          {!silent && data.frequencies[activeBin] != null && (
            <g aria-hidden="true">
              <line
                x1={hzToX(activeHz)}
                x2={hzToX(activeHz)}
                y1={padT}
                y2={padT + plotH}
                stroke="rgba(56, 189, 248, 0.55)"
              />
              <line
                x1={padL}
                x2={W - padR}
                y1={dbToY(activeDb)}
                y2={dbToY(activeDb)}
                stroke="rgba(168, 85, 247, 0.35)"
              />
              <circle
                cx={hzToX(activeHz)}
                cy={dbToY(activeDb)}
                r={4.8}
                fill="#38bdf8"
                stroke="#0b0e14"
                strokeWidth={1.6}
              />
              <g
                transform={`translate(${Math.min(W - 196, Math.max(padL + 6, hzToX(activeHz) + 8))}, ${Math.max(padT + 6, dbToY(activeDb) + 8)})`}
              >
                <rect
                  width="154"
                  height="23"
                  rx="6"
                  fill="#121722"
                  stroke="rgba(56, 189, 248, 0.5)"
                />
                <text
                  x="77"
                  y="15"
                  textAnchor="middle"
                  fill="#f3f5f8"
                  fontSize="10.5"
                  fontFamily="JetBrains Mono, monospace"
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
                stroke={isPeak ? "#e5c17a" : "#38bdf8"}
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
