import { useMemo } from "react";

const formatHz = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 1 });

function contour(points: number[], low: number, high: number) {
  // Draw one segment per sounding interval. Silence breaks the line.
  const commands: string[] = [];
  points.forEach((hz, i) => {
    if (!hz) return;
    const y = 61 - 54 * (Math.log2(hz) - low) / (high - low);
    commands.push(`${points[i-1] ? "L" : "M"}${i} ${y.toFixed(2)}H${i + 1}`);
  });
  return commands.join(" ");
}

export function PitchTimeline({
  lanes, all, position, length, move,
}: {
  lanes: number[][];
  all: number[][][];
  position: number;
  length: number;
  move: (seconds: number) => void;
}) {
  const paths = useMemo(() => {
    // Keep the same pitch scale between A and B, including a flat single note.
    const notes = all.flat(2).filter((x) => x > 0).map((x) => Math.log2(x));
    const min = Math.min(...notes);
    const max = Math.max(...notes);
    const margin = Math.max(.05, (.25 - (max - min)) / 2);
    return lanes.map((lane) => contour(lane, min - margin, max + margin));
  }, [lanes, all]);
  const width = lanes[0].length;
  const cursor = width * position / length;
  const index = Math.min(width - 1, Math.floor(cursor));
  return (
    <div className="pitchTimeline">
      <div className="pitchLegend">
        {lanes.map((lane, i) => (
          <span key={i}>
            {i === 0 ? "Giai điệu" : "Âm đi kèm"} · {lane[index] ? formatHz.format(lane[index]) + " Hz" : "Nghỉ"}
          </span>
        ))}
        <small>Cao độ mẫu tổng hợp · Chọn một giây để tua</small>
      </div>
      <div className="pitchTrack" role="group" aria-label="Tua theo giây">
        {Array.from({ length: Math.ceil(length) }, (_, i) => (
          <button type="button" key={i} aria-label={`Tua đến giây ${i}`}
            aria-current={Math.floor(position) === i ? "step" : undefined} onClick={() => move(i)}>
            {i} s
          </button>
        ))}
        <svg viewBox={`0 0 ${width} 68`} preserveAspectRatio="none" role="img" aria-label="Cao độ mẫu theo thời gian">
          {paths.map((d, i) => (
            <path key={i} d={d} fill="none" stroke={i ? "#c5abff" : "#77dbe5"} strokeWidth={i ? 2 : 3}
              strokeDasharray={i ? "6 4" : undefined} vectorEffect="non-scaling-stroke" />
          ))}
          <path d={`M${cursor} 0v68`} stroke="#ffd699" strokeWidth="2" vectorEffect="non-scaling-stroke" />
        </svg>
      </div>
    </div>
  );
}
