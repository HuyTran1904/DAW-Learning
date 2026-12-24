// Architectural Studio Hardware Cluster (Rotary Timing Dial + 8-Segment dBFS Meter)
// Replaces the legacy decorative keyboard illustration on /today Hero.
export function Cover({
  active = false,
  position = 0,
  level = 0,
  offsetMs = 150,
  mode = "clap",
}: {
  active?: boolean;
  position?: number;
  level?: number;
  offsetMs?: number;
  mode?: "clap" | "lesson";
} = {}) {
  // Angle in degrees: 0 ms = 0 deg (12 o'clock), +150 ms = -38 deg, or sweep gently while playing
  const baseAngle =
    mode === "lesson"
      ? 24
      : Math.max(-55, Math.min(55, -(offsetMs / 150) * 36));
  const liveWobble = active ? Math.sin(position * Math.PI * 8) * 8 : 0;
  const angle = baseAngle + liveWobble;

  // 8 vertical meter bars (emerald -> champagne gold)
  const resting = [0.24, 0.34, 0.46, 0.58, 0.7, 0.82, 0.68, 0.52];
  const bars = resting.map((r, idx) => {
    if (!active) return r;
    const dynamic = Math.min(
      1,
      Math.max(0.16, level * 2.4 * (0.65 + 0.35 * Math.sin(position * 24 + idx))),
    );
    return Math.max(0.18, Math.min(1, dynamic * (0.55 + idx * 0.07)));
  });
  const readoutDb = active
    ? (20 * Math.log10(Math.max(0.05, Math.min(0.98, level * 1.9)))).toFixed(1)
    : "-3.2";

  return (
    <div className={"atelierHardware" + (active ? " isLive" : "")} aria-hidden="true">
      <div className="atelierDialBlock">
        <svg className="atelierDialSvg" viewBox="0 0 120 120">
          {Array.from({ length: 24 }, (_, i) => {
            const deg = i * 15;
            const highlight = i === 0 || i === 22 || i === 23;
            return (
              <line
                key={i}
                x1="60"
                y1="10"
                x2="60"
                y2={i % 6 === 0 ? "17" : "14"}
                stroke={
                  highlight
                    ? "#d6b27c"
                    : "rgba(255, 255, 255, 0.2)"
                }
                strokeWidth={i % 6 === 0 ? "1.6" : "1.1"}
                transform={`rotate(${deg} 60 60)`}
              />
            );
          })}
          <circle
            cx="60"
            cy="60"
            r="38"
            fill="#0c0c0f"
            stroke="rgba(255, 255, 255, 0.08)"
            strokeWidth="1.2"
          />
          <circle
            cx="60"
            cy="60"
            r="31"
            fill="none"
            stroke="rgba(214, 178, 124, 0.16)"
            strokeWidth="1"
            strokeDasharray="3 3"
          />
          <g transform={`rotate(${angle} 60 60)`}>
            <line
              x1="60"
              y1="60"
              x2="60"
              y2="27"
              stroke="#f4f4f6"
              strokeWidth="1.8"
              strokeLinecap="round"
            />
            <circle cx="60" cy="27" r="2.2" fill="#d6b27c" />
          </g>
          <circle
            cx="60"
            cy="60"
            r="4"
            fill="#18181c"
            stroke="#d6b27c"
            strokeWidth="1.4"
          />
        </svg>
        <div className="atelierDialMeta">
          <small>{mode === "lesson" ? "PHASE LOCK" : "CLAP OFFSET"}</small>
          <strong>
            {mode === "lesson"
              ? "100.0 BPM"
              : `${offsetMs > 0 ? "+" : ""}${offsetMs.toFixed(1)} ms`}
          </strong>
        </div>
      </div>

      <div className="atelierMeterBlock">
        <div className="atelierMeterHead">
          <small>MỨC TÍN HIỆU</small>
          <span>{readoutDb} dBFS</span>
        </div>
        <div className="atelierMeterBars">
          {bars.map((h, i) => (
            <span
              key={i}
              className={"atelierBar" + (i >= 5 ? " gold" : " emerald")}
              style={{ height: `${Math.round(h * 100)}%` }}
            />
          ))}
        </div>
        <div className="atelierMeterScale">
          <span>-24</span>
          <span>-12</span>
          <span>0</span>
        </div>
      </div>
    </div>
  );
}
