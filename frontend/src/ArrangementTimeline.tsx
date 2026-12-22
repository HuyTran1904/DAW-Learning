import { memo, useMemo } from "react";
import type { ArrangementMap } from "./models";

const Bars = memo(function Bars({ guide, bar }: { guide: ArrangementMap; bar: number }) {
  return guide.peaks.map((layer, row) => {
    const width = layer.length / guide.bars;
    return (
      <span key={row} className="layerStrip" aria-hidden="true">
        {layer.slice(bar * width, (bar + 1) * width).map((peak, index) => (
          <i key={index} style={{ height: peak ? Math.max(8, peak) + "%" : 0 }} />
        ))}
      </span>
    );
  });
});

export function ArrangementTimeline({ guide, position, length, move }: {
  guide: ArrangementMap;
  position: number;
  length: number;
  move: (seconds: number) => void;
}) {
  const width = length / guide.bars;
  const active = Math.min(guide.bars - 1, Math.floor(position / width));
  const labels = useMemo(() => Array.from({ length: guide.bars }, (_, bar) => {
    const playing = guide.tracks.filter((_, row) => {
      const layer = guide.peaks[row];
      const cells = layer.length / guide.bars;
      return layer.slice(bar * cells, (bar + 1) * cells).some(Boolean);
    });
    return `Ô ${bar + 1} · ${playing.join(", ") || "Nghỉ"}`;
  }), [guide]);
  return (
    <div className="arrangementTimeline" role="group" aria-label="Bố cục theo ô nhịp">
      <div className="arrangementLegend" aria-hidden="true">
        <span>4/4</span>
        {guide.tracks.map((name) => <span key={name}>{name}</span>)}
      </div>
      {labels.map((label, bar) => (
        <button key={bar} type="button" aria-label={label}
          aria-current={bar === active ? "step" : undefined}
          onClick={() => move(bar * width)}>
          <span>Ô {bar+1}</span>
          <Bars guide={guide} bar={bar} />
          {bar === active && (
            <i className="arrangementCursor" aria-hidden="true"
              style={{ left: ((position / width - bar) * 100) + "%" }} />
          )}
        </button>
      ))}
    </div>
  );
}
