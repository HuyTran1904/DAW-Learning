import type { Metric } from "./models";

interface MixBroadcastMetersProps {
  metrics?: Metric[];
  monoCheck: boolean;
}

function findMetric(metrics: Metric[] | undefined, keywords: string[]): number | null {
  if (!metrics) return null;
  for (const m of metrics) {
    const low = m.name.toLowerCase();
    if (keywords.some((k) => low.includes(k))) {
      if (m.value !== null && Number.isFinite(m.value)) return m.value;
    }
  }
  return null;
}

export function MixBroadcastMeters({
  metrics,
  monoCheck,
}: MixBroadcastMetersProps) {
  const lufs = findMetric(metrics, ["lufs", "integrated"]);
  const peak = findMetric(metrics, ["true peak", "dbtp", "sample peak", "peak"]);
  const crest = findMetric(metrics, ["crest", "dynamic", "độ động", "dr"]);
  const rawPhase = findMetric(metrics, ["phase", "tương quan", "correlation", "mono"]);

  const phaseVal = monoCheck ? 1 : rawPhase;

  const lufsPct =
    lufs !== null ? Math.max(4, Math.min(100, ((lufs + 36) / 36) * 100)) : 0;
  const peakPct =
    peak !== null ? Math.max(4, Math.min(100, ((peak + 24) / 24) * 100)) : 0;
  const crestPct =
    crest !== null ? Math.max(4, Math.min(100, (crest / 20) * 100)) : 0;
  const phaseThumbPct =
    phaseVal !== null
      ? Math.max(4, Math.min(96, ((phaseVal + 1) / 2) * 100))
      : 50;

  const peakHot = peak !== null && peak > -1.0;
  const lufsHot = lufs !== null && lufs > -9.0;

  return (
    <section
      className="mxMetersRow"
      aria-label="4 chỉ số Broadcast Meter"
    >
      {/* 1. LUFS Integrated */}
      <article className="calm-subpanel mxMeterTile">
        <div className="mxMeterHead">
          <span className="mxMeterLbl studioMono">LUFS INTEGRATED</span>
          <span className="mxMeterUnit studioMono">LUFS</span>
        </div>
        <strong className={`mxMeterVal studioMono${lufsHot ? " isWarn" : lufs !== null ? " isGood" : ""}`}>
          {lufs !== null ? lufs.toFixed(1) : "—"}
        </strong>
        <div className="mxMeterBar" aria-hidden="true">
          <span
            className={`mxMeterFill${lufsHot ? " isWarn" : " isGood"}`}
            style={{ width: `${lufsPct}%` }}
          />
        </div>
      </article>

      {/* 2. True Peak dBTP */}
      <article className="calm-subpanel mxMeterTile">
        <div className="mxMeterHead">
          <span className="mxMeterLbl studioMono">TRUE PEAK</span>
          <span className="mxMeterUnit studioMono">dBTP</span>
        </div>
        <strong className={`mxMeterVal studioMono${peakHot ? " isClip" : peak !== null ? " isGood" : ""}`}>
          {peak !== null ? `${peak.toFixed(1)} dB` : "—"}
        </strong>
        <div className="mxMeterBar" aria-hidden="true">
          <span
            className={`mxMeterFill${peakHot ? " isClip" : " isGood"}`}
            style={{ width: `${peakPct}%` }}
          />
        </div>
      </article>

      {/* 3. Dynamic Range / Crest */}
      <article className="calm-subpanel mxMeterTile">
        <div className="mxMeterHead">
          <span className="mxMeterLbl studioMono">DYNAMIC RANGE</span>
          <span className="mxMeterUnit studioMono">LU / dB</span>
        </div>
        <strong className="mxMeterVal studioMono">
          {crest !== null ? `${crest.toFixed(1)}` : "—"}
        </strong>
        <div className="mxMeterBar" aria-hidden="true">
          <span
            className="mxMeterFill isWarm"
            style={{ width: `${crestPct}%` }}
          />
        </div>
      </article>

      {/* 4. Phase Correlation -1..+1 */}
      <article className="calm-subpanel mxMeterTile">
        <div className="mxMeterHead">
          <span className="mxMeterLbl studioMono">PHASE CORRELATION</span>
          <span className={`mxMeterUnit studioMono${monoCheck ? " isMonoTag" : ""}`}>
            {monoCheck ? "MONO" : "-1..+1"}
          </span>
        </div>
        <strong
          className={`mxMeterVal studioMono${
            phaseVal !== null && phaseVal < 0
              ? " isClip"
              : phaseVal !== null
                ? " isGood"
                : ""
          }`}
        >
          {phaseVal !== null
            ? `${phaseVal >= 0 ? "+" : ""}${phaseVal.toFixed(2)}`
            : "—"}
        </strong>
        <div className="mxPhaseTrack" aria-hidden="true">
          <i className="mxPhaseZero" />
          <span
            className="mxPhaseThumb"
            style={{
              left: `${phaseThumbPct}%`,
              opacity: phaseVal !== null ? 1 : 0.35,
            }}
          />
        </div>
      </article>
    </section>
  );
}
