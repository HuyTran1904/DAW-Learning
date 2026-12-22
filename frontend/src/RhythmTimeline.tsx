import { useMemo } from "react";
import type { RhythmMap } from "./models";

const formatter = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 1 });

function ms(value: number) {
  return formatter.format(value) + " ms";
}

export function RhythmTimeline({
  map, position, length, move, sample, selected = true, lanes,
}: {
  map: RhythmMap;
  position: number;
  length: number;
  move: (seconds: number) => void;
  sample?: "A" | "B";
  selected?: boolean;
  lanes?: number[];
}) {
  const beat = 60 / map.bpm;
  const count = Math.round(length / beat);
  const active = Math.min(count - 1, Math.floor(position / beat));
  const tones = lanes ?? [...new Set(map.hits.map((hit) => hit.hz ?? 0))].sort((a, b) => a - b);
  const beats = useMemo(() => Array.from({ length: count }, (_, i) => {
    const start = i * beat * 1000;
    const hits = map.hits.filter((h) => h.start_ms >= start && h.start_ms < start + beat * 1000);
    const continued = map.hits.filter(h => h.start_ms < start && h.start_ms + h.duration_ms > start);
    const description = hits.map((h) => {
      const offset = h.start_ms - start;
      const sound = h.hz ? h.hz + " Hz" : "tiếng xì";
      return (offset ? "sau mốc " + ms(offset) : "trùng mốc") + ", dài " + ms(h.duration_ms) + ", " + sound;
    });
    for (const h of continued) {
      description.push("Ngân từ phách trước thêm " + ms(h.start_ms + h.duration_ms - start));
    }
    const detail = description.join(" · ") || "Không có tiếng mới";
    const spacing = hits.length > 1 ? hits[1].start_ms - hits[0].start_ms : 0;
    let short = detail;
    if (!continued.length && spacing && hits.every(h => h.duration_ms === hits[0].duration_ms)) {
      const regular = hits.every((h, n) => h.start_ms === start + spacing * n);
      const timing = regular
        ? "cách nhau " + ms(spacing)
        : "ở " + hits.map(h => formatter.format(h.start_ms - start)).join(" / ") + " ms";
      short = `${hits.length} tiếng ${timing} · Mỗi tiếng dài ${ms(hits[0].duration_ms)}`;
    }
    return { detail, short };
  }), [count, map, beat]);
  return (
    <div className="rhythmTimeline" data-selected={selected}>
      {sample && <strong className="rhythmLetter" aria-hidden="true">{sample}</strong>}
      <div className="rhythmTrack" role="group"
        style={{ minHeight: 30 + tones.length * 13 }}
        aria-label={sample ? "Nghe bản " + sample + " từ phách" : "Thời điểm từng cú gõ"}>
        {beats.map(({ detail }, i) => (
          <button key={i} type="button" title={detail} aria-label={`Phách ${i + 1} · ${detail}`}
            aria-current={i === active ? "step" : undefined} onClick={() => move(i * beat)}>
            <span>{i + 1}</span>
          </button>
        ))}
        {map.hits.map((h, i) => {
          const tone = tones.indexOf(h.hz ?? 0);
          const playing = position * 1000 >= h.start_ms && position * 1000 < h.start_ms + h.duration_ms;
          return (
            <i key={i} aria-hidden="true" className={playing && selected ? "hitNow" : ""}
              style={{
                left: (h.start_ms / (length * 10)) + "%",
                width: (h.duration_ms / (length * 10)) + "%",
                bottom: 6 + 13 * tone,
                background: ["#7dd4e8", "#c4a7ff", "#efba89", "#82dfb9", "#e8a8cf", "#aebaff", "#ffe298"][tone % 7],
                height: 5 + h.level * 7,
              }} />
          );
        })}
        <b aria-hidden="true" style={{ left: (position / length * 100) + "%" }} />
      </div>
      <div className="rhythmReadout">
        <strong>Phách {active + 1}</strong>
        <span>{beats[active].short}</span>
      </div>
    </div>
  );
}
