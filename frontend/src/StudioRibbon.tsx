import { GraduationCap, SlidersVertical, Award } from "lucide-react";

export function StudioRibbon({
  kind,
  title,
}: {
  kind: "learn" | "studio" | "progress";
  title: string;
}) {
  const Icon = {
    learn: GraduationCap,
    studio: SlidersVertical,
    progress: Award,
  }[kind];
  return (
    <h1 className={"ribbon " + kind}>
      <Icon aria-hidden="true" />
      {title}
      <svg
        aria-hidden="true"
        className="filament"
        viewBox="0 0 420 92"
        preserveAspectRatio="none"
      >
        <defs>
          <linearGradient id="ribbonTint">
            <stop stopColor="#62dfff" stopOpacity="0" />
            <stop offset=".38" stopColor="#55e9ff" />
            <stop offset=".76" stopColor="#ab88ff" />
            <stop offset="1" stopColor="#ef9fff" />
          </linearGradient>
        </defs>
        <g stroke="url(#ribbonTint)" fill="none">
          {Array.from({ length: 13 }, (_, i) => (
            <path
              key={i}
              opacity={0.8 - i * 0.048}
              d={`M0 ${55 + i * 3} C90 ${-55 + i * 11} 124 ${138 - i * 7} 210 46 S340 ${125 - i * 8} 425 ${23 + i * 3}`}
            />
          ))}
        </g>
        {kind === "studio"
          ? Array.from({ length: 36 }, (_, i) => {
              const height = 4 + Math.sin(i * 0.36) ** 2 * 46;
              return (
                <rect
                  key={i}
                  x={130 + 7 * i}
                  y={46 - height / 2}
                  width="3"
                  height={height}
                  rx="1.5"
                  fill={i < 16 ? "#80edff" : "#d7a8ff"}
                />
              );
            })
          : [
              [119, 50],
              [210, 46],
              [265, 15],
              [363, 57],
            ].map(([cx, cy], i) => (
              <g key={cx} fill={i < 2 ? "#80faff" : "#e1a3ff"}>
                <circle cx={cx} cy={cy} r="10" opacity=".2" />
                <circle cx={cx} cy={cy} r="4" stroke="white" />
              </g>
            ))}
      </svg>
    </h1>
  );
}
