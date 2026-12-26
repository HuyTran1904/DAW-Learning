import { useEffect, useRef, useState } from "react";
import type { ReviewResult, SectionLevel } from "./models";
import { activity, checkAlignment } from "./activityMetrics";

type Track = { file: File; sections: SectionLevel[] };

export function StemActivity({
  sections,
  rate,
  active,
  at,
  hear,
  playing,
}: {
  sections: SectionLevel[];
  rate: number;
  active: SectionLevel;
  at: number;
  hear: (t: number, file?: File) => void;
  playing: File | null;
}) {
  const [tracks, setTracks] = useState<Track[]>([]);
  const [status, report] = useState("");
  const [pending, busy] = useState(false);
  const [threshold, adjust] = useState(-45);
  const [aligned, confirm] = useState(false);
  const request = useRef<AbortController | null>(null);
  const input = useRef<HTMLInputElement | null>(null);
  useEffect(() => () => request.current?.abort(), []);
  function clear() {
    request.current?.abort();
    request.current = null;
    busy(false);
    setTracks([]);
    confirm(false);
    report("");
    window.dispatchEvent(new Event("stopcoach"));
  }
  async function measure() {
    const files = Array.from(input.current?.files ?? []);
    if (
      files.length < 2 ||
      files.length > 16 ||
      files.some((f) => !f.size || f.size > 96 * 1024 * 1024)
    ) {
      report("Chọn từ 2 đến 16 tệp WAV, tối đa 96 MiB mỗi tệp.");
      return;
    }
    if (!aligned) return;
    const task = new AbortController();
    request.current = task;
    window.dispatchEvent(new Event("stopcoach"));
    busy(true);
    setTracks([]);
    const rows: Track[] = [];
    const markers = sections.map(({ name, start }) => ({ name, start }));
    const header = encodeURIComponent(
      JSON.stringify({ kind: "arrangement", markers }),
    );
    try {
      for (const file of files) {
        report("Đang đo bè " + (rows.length + 1) + " / " + files.length);
        const timer = setTimeout(() => task.abort(), 60000);
        try {
          const response = await fetch(
            "/api/v1/studio-review?size=" + file.size,
            {
              method: "POST",
              headers: { "x-classroom": "1", "x-review": header },
              body: new Blob([file]),
              signal: task.signal,
            },
          );
          if (!response.ok) throw Error();
          const r: ReviewResult = await response.json();
          if (
            !r.sections ||
            !checkAlignment(sections, rate, r.sections, r.section_rate ?? 0)
          )
            throw Error();
          rows.push({ file, sections: r.sections });
          if (task.signal.aborted) throw Error();
        } finally {
          clearTimeout(timer);
        }
      }
      setTracks(rows);
      report("Đã đo " + rows.length + " bè.");
    } catch {
      if (request.current === task)
        report(
          task.signal.aborted
            ? "Đo quá lâu. Thử lại với từng nhóm nhỏ."
            : "Kiểm tra bè " +
                (rows.length + 1) +
                ". Cần WAV cùng thời lượng, tần số lấy mẫu và mốc xuất với bản phối.",
        );
    } finally {
      if (request.current === task) {
        busy(false);
        request.current = null;
      }
    }
  }
  const metrics = tracks.length
    ? sections.map((_, i) =>
        activity(
          tracks.map((t) => t.sections[i]),
          threshold,
          rate,
        ),
      )
    : [];
  const current = metrics[sections.indexOf(active)];
  return (
    <details
      className="stemActivity"
      onToggle={(e) => {
        if (!e.currentTarget.open) {
          clear();
          if (input.current) input.current.value = "";
        }
      }}
    >
      <summary>Mật độ từng phần · đo thêm stem</summary>
      <p>
        Xuất mỗi bè thành một WAV từ cùng vùng Playlist, kể cả khoảng lặng đầu.
        Không chọn cả nhóm và từng bè của chính nhóm đó.
      </p>
      <div className="tools">
        <label>
          Chọn 2–16 stem WAV
          <input
            type="file"
            accept=".wav"
            ref={input}
            multiple
            onChange={clear}
          />
        </label>
        <label>
          <input
            type="checkbox"
            checked={aligned}
            onChange={(e) => {
              if (!e.target.checked) clear();
              else confirm(true);
            }}
          />
          Cùng mốc với bản phối
        </label>
        {pending ? (
          <button type="button" onClick={clear}>
            Hủy đo bè
          </button>
        ) : (
          <button
            type="button"
            disabled={!aligned}
            onClick={() => void measure()}
          >
            Đo các bè
          </button>
        )}
      </div>
      <span role="status">{status}</span>
      {current && (
        <>
          <label>
            Ngưỡng hoạt động · {threshold} dBFS
            <input
              type="range"
              min={-75}
              max={-15}
              step={1}
              value={threshold}
              onChange={(e) => adjust(Number(e.target.value))}
            />
          </label>
          <small>
            Trung bình số bè vượt hoặc bằng ngưỡng RMS tại mỗi khoảng đo. Chọn
            một phần để nghe bản phối.
          </small>
          <div className="sectionLevels">
            {metrics.map((row, i) => (
              <button
                key={sections[i].start}
                type="button"
                onClick={() => hear(sections[i].start)}
                aria-pressed={sections[i] === active}
              >
                <b>
                  {sections[i].name} · {sections[i].start.toFixed(3)} s
                </b>
                <span>
                  {row.mean.toFixed(2)} bè · tối đa {row.peak}
                </span>
              </button>
            ))}
          </div>
          <strong>
            {active.name} · nghe quanh {at.toFixed(3)} s
          </strong>
          <div className="tools">
            <button type="button" onClick={() => hear(at)}>
              Nghe lại bản phối
            </button>{" "}
            <button
              type="button"
              onClick={() => window.dispatchEvent(new Event("stopcoach"))}
            >
              Dừng phát
            </button>
          </div>
          <div className="stemTracks">
            {tracks.map(({ file }, i) => (
              <button
                key={i}
                type="button"
                aria-pressed={playing === file}
                onClick={() => hear(at, file)}
              >
                <span>
                  ▶ Bè {i + 1} · {file.name}
                </span>
                <progress
                  max={100}
                  value={current.percent[i]}
                  aria-label={"Tỉ lệ thời gian bè " + (i + 1)}
                />
                <b>{current.percent[i]}%</b>
              </button>
            ))}
          </div>
          <p>
            Tỉ lệ thời gian từng bè đạt ngưỡng trong phần đang chọn. Cửa sổ 0,5
            giây được cắt đúng tại mốc, tính theo thời lượng thực.
          </p>
          <small>
            Đếm các tệp bạn chọn. Một stem có thể chứa nhiều nhạc cụ. Đuôi vang,
            nhiễu và mức xuất ảnh hưởng kết quả. Cùng độ dài chưa chứng minh
            đúng điểm vào.
          </small>
          <p>
            Nghe từng bè và cả bản phối tại cùng mốc. Đổi ngưỡng khoảng 6 dB và
            kiểm tra xem bè nào làm kết quả thay đổi.
          </p>
        </>
      )}
    </details>
  );
}
