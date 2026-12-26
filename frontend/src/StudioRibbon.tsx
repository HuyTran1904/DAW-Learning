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
  const subtitle = {
    learn: "ATELIER CURRICULUM · 65 KỸ NĂNG",
    studio: "PRECISION DAW WORKSPACE",
    progress: "HỒ SƠ ĐỘ CHUẨN & MINH CHỨNG",
  }[kind];
  return (
    <h1 className={"ribbon atelierRibbon " + kind}>
      <span className="ribbonCrest" aria-hidden="true">
        <Icon />
      </span>
      <span className="ribbonCopy">
        <small aria-hidden="true">{subtitle}</small>
        <span>{title}</span>
      </span>
      <svg
        aria-hidden="true"
        className="filament"
        viewBox="0 0 360 56"
        preserveAspectRatio="none"
      >
        <defs>
          <linearGradient id="atelierHairline" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0%" stopColor="#d6b27c" stopOpacity="0" />
            <stop offset="55%" stopColor="#d6b27c" stopOpacity="0.45" />
            <stop offset="100%" stopColor="#f4f4f6" stopOpacity="0.18" />
          </linearGradient>
        </defs>
        <line
          x1="10"
          y1="28"
          x2="350"
          y2="28"
          stroke="url(#atelierHairline)"
          strokeWidth="1"
        />
        {Array.from({ length: 24 }, (_, i) => {
          const h = 4 + Math.sin(i * 0.45) ** 2 * 26;
          return (
            <line
              key={i}
              x1={140 + i * 8}
              y1={28 - h / 2}
              x2={140 + i * 8}
              y2={28 + h / 2}
              stroke="#d6b27c"
              strokeOpacity={0.14 + (i / 24) * 0.36}
              strokeWidth="1.2"
            />
          );
        })}
      </svg>
    </h1>
  );
}
