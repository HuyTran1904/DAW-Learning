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

  const readoutDb = level > 0 ? 20 * Math.log10(level) : -Infinity;
  const meterSteps = [-42, -36, -30, -24, -18, -12, -6, 0];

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
          <small>{mode === "lesson" ? "Luyện tập" : "Độ lệch clap"}</small>
          <strong>
            {mode === "lesson"
              ? "Theo bài"
              : `${offsetMs > 0 ? "+" : ""}${offsetMs.toFixed(1)} ms`}
          </strong>
        </div>
      </div>

      <div className="atelierMeterBlock">
        <div className="atelierMeterHead">
          <small>MỨC TÍN HIỆU</small>
          <span>{!active ? "Đang dừng" : level > 0 ? readoutDb.toFixed(1) + " dBFS" : "−∞ dBFS"}</span>
        </div>
        <div className="atelierMeterBars">
          {meterSteps.map((threshold, i) => (
            <span
              key={i}
              className={"atelierBar" + (i >= 5 ? " gold" : " emerald")}
              style={{ opacity: active && readoutDb >= threshold ? 1 : 0.18, height: `${24 + i * 10}%` }}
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
