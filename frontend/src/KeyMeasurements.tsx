import { useEffect, useRef, useState } from "react";
import type { KeyReport, KeyRow } from "./models";

function describe(report: KeyReport, row: KeyRow) {
  const time = (v: number | null) => (v === null ? "chưa rõ" : v + " ms");
  return [
    "MIDI " + report.digest.slice(0, 10),
    "Track " + row.track + " · Kênh " + row.channel,
    "PPQ " + report.ppq,
    row.bpm + " BPM lúc vào" + (row.default_tempo ? " (mặc định)" : ""),
    "Nốt " + row.pitch + " · vào " + time(row.start_ms),
    "Velocity " + row.velocity,
    "Giữ lệnh " + time(row.hold_ms),
    "Ngân thêm theo CC64 " + time(row.sustain_ms),
    row.issue,
  ]
    .filter(Boolean)
    .join(" · ");
}

export function KeyMeasurements({
  saved,
  save,
}: {
  saved: string;
  save: (value: string) => void;
}) {
  const [report, show] = useState<KeyReport>();
  const [index, select] = useState(0);
  const [message, say] = useState("");
  const [stale, markStale] = useState(false);
  const [loading, setLoading] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const pending = useRef<AbortController | null>(null);
  useEffect(() => () => pending.current?.abort(), []);

  async function inspect(file?: File) {
    pending.current?.abort();
    setLoading(false);
    markStale(true);
    if (!file) return say("");
    if (!file.size || file.size > 512 * 1024)
      return say("Chọn tệp MIDI có dữ liệu, tối đa 512 KiB.");
    const controller = new AbortController();
    pending.current = controller;
    setLoading(true);
    say("Đang đọc sự kiện trên máy…");
    const timer = window.setTimeout(() => {
      if (controller === pending.current) {
        controller.abort();
        setLoading(false);
        say("Đọc quá lâu. Thử xuất một đoạn ngắn hơn.");
      }
    }, 15000);
    try {
      const res = await fetch("/api/v1/self/keys", {
        method: "POST",
        body: file,
        headers: { "x-classroom": "1" },
        signal: controller.signal,
      });
      if (!res.ok) {
        if (!controller.signal.aborted)
          say(
            res.status === 422
              ? "Chưa đọc được. Kiểm loại MIDI 0 hoặc 1, PPQ và 1–256 đầu nốt."
              : "Máy chủ chưa đọc được tệp. Kiểm kết nối cục bộ và thử lại.",
          );
        return;
      }
      const data: KeyReport = await res.json();
      if (controller.signal.aborted) return;
      select(0);
      show(data);
      markStale(false);
      say(
        "Đã đọc " +
          data.rows.length +
          " đầu nốt · " +
          data.tempo_changes +
          " sự kiện tempo.",
      );
    } catch {
      if (!controller.signal.aborted)
        say("Chưa đọc được. Kiểm ứng dụng đang chạy và chọn lại tệp.");
    } finally {
      window.clearTimeout(timer);
      if (pending.current === controller) {
        pending.current = null;
        setLoading(false);
      }
    }
  }

  const line = report ? describe(report, report.rows[index]) : "";
  const notes = saved ? saved.split("\n") : [];
  const next = [...notes, line].join("\n");
  return (
    <details className="key-measurements">
      <summary>Đo nốt và pedal từ MIDI · tùy chọn</summary>
      <p>
        Đọc trên máy, tối đa 256 đầu nốt và 512 KiB. PPQ là số tick mỗi nốt đen.
        Thời gian tính từ đầu tệp. Chỉ dòng bạn chọn mới được thêm vào nháp.
      </p>
      <label>
        MIDI đoạn đàn
        <input
          type="file"
          ref={input}
          accept=".mid,.midi"
          onChange={(ev) => {
            const file = ev.currentTarget.files?.[0];
            void inspect(file);
          }}
        />
      </label>
      <p aria-live="polite">{message}</p>
      {stale && report && <p>Số đo đang hiện thuộc tệp trước.</p>}
      {stale && message && !loading && (
        <button
          type="button"
          onClick={() => void inspect(input.current?.files?.[0])}
        >
          Đọc lại tệp
        </button>
      )}
      {report && (
        <>
          <label>
            Chọn đầu nốt
            <select
              value={index}
              onChange={(ev) => select(Number(ev.target.value))}
            >
              {report.rows.map((row, i) => (
                <option key={i} value={i}>
                  {i + 1} · {row.start_ms} ms · Nốt {row.pitch} · Track{" "}
                  {row.track} · Kênh {row.channel}
                </option>
              ))}
            </select>
          </label>
          <p aria-live="polite">{line}</p>
          {!stale && (
            <button
              type="button"
              disabled={notes.includes(line) || next.length > 6000}
              onClick={() => save(next)}
            >
              Ghi nốt vào nháp
            </button>
          )}
          <p>
            CC64 từ 64 được tính là giữ trên cùng track và kênh. Kiểm lại lúc
            nhả trong FL Studio. Lệnh MIDI không đo ngón tay, lực thật hay đuôi
            âm thanh.
          </p>
          {next.length > 6000 && (
            <p>Đã hết chỗ cho số đo. Bỏ một dòng trước khi ghi thêm.</p>
          )}
        </>
      )}
      {notes.length > 0 && (
        <>
          <h3>Số đo trong lượt này</h3>
          <p>
            Đối chiếu mã tệp và vị trí. Khi chọn tệp khác, các dòng đã ghi vẫn
            giữ mã cũ.
          </p>
          {notes.map((note, i) => (
            <p key={i}>
              {note}{" "}
              <button
                type="button"
                onClick={() => save(notes.filter((_, j) => i !== j).join("\n"))}
              >
                Bỏ dòng {i + 1}
              </button>
            </p>
          ))}
        </>
      )}
    </details>
  );
}
