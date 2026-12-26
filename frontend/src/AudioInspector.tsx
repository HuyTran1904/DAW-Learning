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

function smoothCatmullPath(coords: readonly (readonly [number, number])[]): string {
  if (!coords.length) return "";
  if (coords.length === 1) return `M${coords[0][0].toFixed(1)},${coords[0][1].toFixed(1)}`;
  let d = `M${coords[0][0].toFixed(1)},${coords[0][1].toFixed(1)}`;
  for (let i = 0; i < coords.length - 1; i++) {
    const p0 = coords[Math.max(0, i - 1)];
    const p1 = coords[i];
    const p2 = coords[i + 1];
    const p3 = coords[Math.min(coords.length - 1, i + 2)];
    const cp1x = p1[0] + (p2[0] - p0[0]) / 6;
    const cp1y = p1[1] + (p2[1] - p0[1]) / 6;
    const cp2x = p2[0] - (p3[0] - p1[0]) / 6;
    const cp2y = p2[1] - (p3[1] - p1[1]) / 6;
    d += ` C${cp1x.toFixed(1)},${cp1y.toFixed(1)} ${cp2x.toFixed(1)},${cp2y.toFixed(1)} ${p2[0].toFixed(1)},${p2[1].toFixed(1)}`;
  }
  return d;
}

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

// Standby Mastering Inspector Shell shown on Left Column before uploading WAV (Matches Banani Image 5)
export function StandbyInspectorShell() {
  return (
    <div className="standbyInspector" aria-hidden="true">
      <div className="standbyMetricsGrid">
        {[
          ["SAMPLE PEAK", "— dBFS", "cyan", 78],
          ["INTEGRATED", "— LUFS", "cyan", 64],
          ["RMS", "— dBFS", "neutral", 58],
          ["CREST FACTOR", "— dB", "gold", 74],
        ].map(([label, val, tone, pct]) => (
          <div className="standbyTile" key={String(label)}>
            <small>{label}</small>
            <strong>{val}</strong>
            <span className="meterBarTrack">
              <span
                className={"meterBarFill " + tone}
                style={{ width: `${pct}%`, opacity: 0.72 }}
              />
            </span>
          </div>
        ))}
      </div>

      <div className="spectrumFrame standbySpectrumCard">
        <div className="spectrumCardHead">
          <strong>Phân tích phổ tần · Logarithmic Spectrum</strong>
          <span className="spectrumHeadIcons">
            <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.4">
              <path d="M3 13V3M8 13V3M13 13V3M1.5 6h3M6.5 10h3M11.5 5h3" />
            </svg>
            <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.4">
              <path d="M2 4h12M2 8h12M2 12h12M5 2.5v3M11 6.5v3M7 10.5v3" />
            </svg>
          </span>
        </div>
        <div className="zoneTabsBar">
          {["Sub", "Bass", "Low-Mid", "Vocal Mid", "Air"].map((z, idx) => (
            <span key={z} className={idx === 2 ? "activeZone" : ""}>
              {z}
            </span>
          ))}
        </div>
        <svg viewBox="0 0 640 198" className="auroraSpectrumPlot">
          <defs>
            <linearGradient id="standbyGold" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#e8ca96" stopOpacity="0.34" />
              <stop offset="68%" stopColor="#d6b27c" stopOpacity="0.09" />
              <stop offset="100%" stopColor="#d6b27c" stopOpacity="0" />
            </linearGradient>
          </defs>
          {[22, 50, 78, 106, 134, 162].map((y, idx) => (
            <g key={y}>
              <line
                x1="14"
                x2="598"
                y1={y}
                y2={y}
                stroke="rgba(255,255,255,0.055)"
              />
              <text x="632" y={y + 3.5} textAnchor="end" fill="#6e6e78" fontSize="10">
                {[0, -12, -24, -36, -48, -60][idx]}
              </text>
            </g>
          ))}
          {[14, 78, 138, 198, 272, 334, 396, 474, 536, 598].map((x, idx) => (
            <g key={x}>
              <line
                x1={x}
                x2={x}
                y1="22"
                y2="162"
                stroke="rgba(255,255,255,0.045)"
              />
              <text
                x={x}
                y="184"
                textAnchor={idx === 0 ? "start" : idx === 9 ? "end" : "middle"}
                fill="#7a7a85"
                fontSize="10"
              >
                {["20", "50", "100", "200", "500", "1k", "2k", "5k", "10k", "20kHz"][idx]}
              </text>
            </g>
          ))}
          {/* Secondary Reference Contour */}
          <path
            d="M 14 134 C 72 86, 128 62, 186 72 C 232 80, 250 74, 290 78 C 344 84, 392 48, 444 76 C 492 102, 536 70, 598 122"
            fill="none"
            stroke="rgba(202, 206, 218, 0.34)"
            strokeWidth="1.25"
          />
          {/* Primary Champagne Gold Curve & Gradient Fill */}
          <path
            d="M 14 148 C 76 108, 132 76, 190 88 C 232 96, 248 74, 272 74 C 318 74, 384 62, 438 86 C 488 108, 536 84, 598 138 L 598 162 L 14 162 Z"
            fill="url(#standbyGold)"
          />
          <path
            d="M 14 148 C 76 108, 132 76, 190 88 C 232 96, 248 74, 272 74 C 318 74, 384 62, 438 86 C 488 108, 536 84, 598 138"
            fill="none"
            stroke="#e4c38e"
            strokeWidth="1.9"
          />
          {/* Crosshair & Readout Pill */}
          <line x1="272" x2="272" y1="22" y2="162" stroke="rgba(214, 178, 124, 0.5)" />
          <line x1="14" x2="598" y1="74" y2="74" stroke="rgba(214, 178, 124, 0.32)" />
          <circle cx="272" cy="74" r="4.5" fill="#f5e3c2" stroke="#0d0d10" strokeWidth="1.5" />
          <g transform="translate(282, 82)">
            <rect width="142" height="23" rx="6" fill="#17171c" stroke="rgba(255,255,255,0.12)" />
            <text x="71" y="15" textAnchor="middle" fill="#e8e8ee" fontSize="10.5" fontFamily="ui-monospace, Consolas, monospace">
              440 Hz · A4 · Chờ đo
            </text>
          </g>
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

  const { linePath, refContourPath, areaPath, peakIdx } = useMemo(() => {
    if (!data.db.length) return { linePath: "", refContourPath: "", areaPath: "", peakIdx: 0 };
    let best = 0;
    const rawCoords = data.db.map((v, i) => {
      if (v > data.db[best]) best = i;
      const hz = data.frequencies[i] ?? minHz;
      const x =
        data.frequencies.length === data.db.length
          ? hzToX(hz)
          : padL + (i * plotW) / Math.max(1, data.db.length - 1);
      const y = dbToY(v);
      return [x, y] as const;
    });
    // Smooth decimation if high bin count, otherwise direct Catmull-Rom
    const step = Math.max(1, Math.floor(rawCoords.length / 32));
    const sampled: [number, number][] = [];
    const refSampled: [number, number][] = [];
    for (let i = 0; i < rawCoords.length; i += step) {
      const slice = rawCoords.slice(i, Math.min(rawCoords.length, i + step));
      const avgX = slice.reduce((s, p) => s + p[0], 0) / slice.length;
      const avgY = slice.reduce((s, p) => s + p[1], 0) / slice.length;
      const peakY = Math.min(...slice.map((p) => p[1]));
      sampled.push([avgX, avgY]);
      refSampled.push([avgX, Math.max(padT + 4, peakY - 8)]);
    }
    const lastPt = rawCoords[rawCoords.length - 1];
    if (sampled[sampled.length - 1][0] < lastPt[0] - 1) {
      sampled.push([lastPt[0], lastPt[1]]);
      refSampled.push([lastPt[0], Math.max(padT + 4, lastPt[1] - 6)]);
    }
    const line = smoothCatmullPath(sampled);
    const refLine = smoothCatmullPath(refSampled);
    const area =
      `${line} L${sampled.at(-1)![0].toFixed(1)},${(padT + plotH).toFixed(1)} ` +
      `L${sampled[0][0].toFixed(1)},${(padT + plotH).toFixed(1)} Z`;
    return { linePath: line, refContourPath: refLine, areaPath: area, peakIdx: best };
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

          {refContourPath && (
            <path
              d={refContourPath}
              fill="none"
              stroke="rgba(202, 206, 218, 0.32)"
              strokeWidth="1.2"
            />
          )}
          {areaPath && <path d={areaPath} fill="url(#atelierWelchGold)" />}
          {linePath && (
            <path
              d={linePath}
              fill="none"
              stroke="#e5c592"
              strokeWidth="1.95"
            />
          )}

          {data.frequencies[activeBin] != null && (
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
        Welch · bin log đến {data.frequencies.at(-1)} Hz, sàn −160 dB. Tỷ lệ năng
        lượng không tự chỉ định dải cần chỉnh EQ.
      </small>
    </div>
  );
}
