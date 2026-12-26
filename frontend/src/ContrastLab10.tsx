import { useMemo, useState } from "react";
import type { DeepLesson } from "./models";
import {
  contrasts,
  contrastScore,
  renderContrast,
  instrument,
  type Contrast,
} from "./contrasts10";
import { midi10 } from "./arrange10";
import { wave24 } from "./pcm10";
import { saveBlob } from "./song";
import { SyncedPlayer } from "./SyncedPlayer";
import { WaveDesk } from "./WaveDesk10";

function Roll({ c }: { c: Contrast }) {
  const rows = [c.a, c.b];
  const notes = [
    ...new Set(
      rows
        .flat()
        .map((h) => (h.tone === "pad" ? instrument(h) : String(h.note))),
    ),
  ].sort((x, y) => parseInt(y) - parseInt(x));
  const label = (h: Contrast["a"][number]) =>
    h.tone === "pad" ? instrument(h) : String(h.note);
  const height = notes.length * 20 + 32;
  return (
    <svg
      role="img"
      aria-label="Lưới phách của hai bản A và B"
      viewBox={"0 0 760 " + 2 * height}
    >
      {rows.map((row, i) => (
        <g key={i} transform={"translate(0 " + height * i + ")"}>
          <text x={12} y={17} fill={i ? "#cab5ff" : "#80dfea"}>
            {"AB"[i]}
          </text>
          {Array.from({ length: c.beats === 5 ? 10 : c.beats }, (_, j) => {
            const x = 92 + (j * 660) / (c.beats === 5 ? 10 : c.beats);
            const index = j % (c.beats === 5 ? 5 : 4);
            return (
              <g key={j}>
                <text x={x} y={17} fill="#d2deeb">
                  {index + 1}
                </text>
                <path
                  d={"M" + x + " 22v" + (height - 30)}
                  stroke={index ? "#2c4057" : "#566e85"}
                />
              </g>
            );
          })}
          {notes.map((n, j) => (
            <text key={n} x={12} y={37 + 20 * j} fill="#d2deeb">
              {n}
            </text>
          ))}
          {row.map((h, j) => (
            <rect
              key={j}
              x={92 + (h.at * 660) / c.beats}
              y={24 + 20 * notes.indexOf(label(h))}
              rx={2}
              width={h.tone === "pad" ? 5 : (h.length * 660) / c.beats - 2}
              height={13}
              fill={i ? "#cab5ff" : "#80dfea"}
              fillOpacity={0.4 + (0.6 * h.velocity) / 127}
            >
              <title>
                {instrument(h)} · {label(h)} · {(h.at / 2).toFixed(3)} s · lực{" "}
                {h.velocity}
              </title>
            </rect>
          ))}
        </g>
      ))}
    </svg>
  );
}

function Example({ id, c }: { id: string; c: Contrast }) {
  const pair = useMemo(() => renderContrast(c), [c]);
  const tools = [...new Set([...c.a, ...c.b].map(instrument))];
  return (
    <div className="example10">
      <p>
        <strong>{c.ask}</strong>
      </p>
      <small>
        120 BPM · {c.beats === 5 ? "5/8" : "4/4"} · {tools.join(" + ")} ·{" "}
        {c.preserve ? "Giữ chênh mức" : "Cân RMS ban đầu"}
      </small>
      <SyncedPlayer
        pair={pair}
        seconds={c.beats / 2}
        preserve={c.preserve}
        explain={c.reason}
      />
      <details>
        <summary>Xem cách làm trên Piano roll và tải bài tập</summary>
        <p>{c.reason}</p>
        <Roll c={c} />
        <p>
          Hàng là số nốt MIDI hoặc tên trống. Cột đếm{" "}
          {c.beats === 5 ? "móc đơn" : "phách đen"}. Vạch trống chỉ điểm đánh.
          Nốt đậm hơn có lực lớn hơn.
        </p>
        <p>
          Trong FL Studio, đặt tempo 120,{" "}
          {c.beats === 5 ? "chọn nhịp 5/8, " : ""}nhập từng MIDI vào dự án trống
          rồi gán tiếng theo kênh. Piano ở kênh 1, bass ở 2, trống ở 10 nếu có.
          Đặt hai WAV cùng đầu ô để so. MIDI chỉ lưu lệnh chơi, âm sắc tùy nhạc
          cụ. WAV mono 48 kHz, 24 bit giữ mức trước cân RMS.
        </p>
        <div className="transport10">
          {[c.a, c.b].map((row, i) => {
            const name = id + "-" + "AB"[i];
            return (
              <div key={i}>
                <button
                  onClick={() =>
                    saveBlob(
                      new Blob([wave24(pair[i].channels, 48000)], {
                        type: "audio/wav",
                      }),
                      name + ".wav",
                    )
                  }
                >
                  Tải WAV {"AB"[i]}
                </button>
                <button
                  onClick={() =>
                    saveBlob(
                      new Blob([midi10(contrastScore(c, row))], {
                        type: "audio/midi",
                      }),
                      name + ".mid",
                    )
                  }
                >
                  Tải MIDI {"AB"[i]}
                </button>
              </div>
            );
          })}
        </div>
      </details>
    </div>
  );
}

export function ContrastLab({ d }: { d: DeepLesson }) {
  const c = contrasts[d.id];
  const [own, choose] = useState(!c);
  return (
    <div className="lab10">
      {c && (
        <div className="transport10">
          <button aria-pressed={!own} onClick={() => choose(false)}>
            Ví dụ trong bài
          </button>
          <button aria-pressed={own} onClick={() => choose(true)}>
            Dùng WAV của tôi
          </button>
        </div>
      )}
      {own ? (
        <>
          <p>
            <strong>{d.predict}</strong>
          </p>
          <p>{d.marker}</p>
          <WaveDesk d={d} />
        </>
      ) : (
        <Example id={d.id} c={c} />
      )}
      <details>
        <summary>Kiểm tra lại trong FL Studio</summary>
        <p>{d.recheck}</p>
        <p>{d.limit}</p>
      </details>
    </div>
  );
}
