import { useEffect, useRef, useState } from "react";
import type { BlindReading } from "./models";

function summary(r: BlindReading) {
  const gain = (n: number) =>
    Math.abs(n) < 0.005 && n !== 0 ? "≈0" : n.toFixed(2);
  const balance =
    r.matched === null
      ? "Không rõ cân mức"
      : r.matched
        ? "Đã cân theo phép đo"
        : "Mức gốc";
  return [
    "CSV ABX " + r.session.slice(0, 12),
    r.focus ?? "Không rõ chủ đề",
    "A " + r.start_a + " s / B " + r.start_b + " s · dài " + r.seconds + " s",
    balance + " · A " + gain(r.gain_a) + " dB / B " + gain(r.gain_b) + " dB",
    "Chọn " + r.choices + " · X " + r.targets,
    "Đúng " + r.score + "/8",
  ].join(" · ");
}

export function BlindEvidence({
  saved,
  save,
}: {
  saved: string;
  save: (s: string) => void;
}) {
  const [message, notify] = useState("");
  const [reading, set] = useState<BlindReading>();
  const controller = useRef<AbortController | null>(null);
  useEffect(() => () => controller.current?.abort(), []);
  async function preview(file: File) {
    controller.current?.abort();
    set(undefined);
    if (file.size === 0 || file.size > 8192)
      return notify("Cần tệp CSV ABX có dữ liệu, tối đa 8 KiB.");
    const task = new AbortController();
    controller.current = task;
    notify("Đang kiểm tám lượt…");
    try {
      const r = await fetch("/api/v1/self/blind", {
        method: "POST",
        body: file,
        headers: { "x-classroom": "1" },
        signal: AbortSignal.any([task.signal, AbortSignal.timeout(10000)]),
      });
      if (!r.ok) {
        if (!task.signal.aborted)
          notify(
            r.status === 422
              ? "CSV không khớp tám lượt ABX. Hãy xuất lại đúng phiên."
              : "Không đọc được. Kiểm máy chủ rồi chọn lại CSV.",
          );
        return;
      }
      const report: BlindReading = await r.json();
      if (!task.signal.aborted) {
        set(report);
        notify("Đã đọc 8 lượt. Đối chiếu mốc với tệp của bạn trước khi ghi.");
      }
    } catch {
      if (!task.signal.aborted)
        notify("Chưa đọc được. Kiểm kết nối rồi chọn lại tệp.");
    }
  }
  const line = reading ? summary(reading) : "";
  const notes = saved ? saved.split("\n") : [];
  const next = [...notes, line].join("\n");
  return (
    <details className="blind91">
      <summary>Đối chiếu phiên ABX · tùy chọn</summary>
      <p>
        Ghi dự đoán và lưu nháp trước.{" "}
        <a href="/studio/compare" target="_blank" rel="noopener noreferrer">
          Mở So sánh ABX ở thẻ mới
        </a>
        . Làm đủ tám lượt, xuất CSV của phiên vừa thử rồi trở lại đây.
      </p>
      <label>
        CSV phiên ABX của bạn
        <input
          type="file"
          accept=".csv"
          onChange={(event) => {
            const file = event.currentTarget.files?.[0];
            event.currentTarget.value = "";
            if (file) void preview(file);
          }}
        />
      </label>
      <p aria-live="polite">{message}</p>
      {reading && (
        <>
          <p>{line}</p>
          <p>
            Đọc từ trái qua phải theo lượt 1–8. Chỗ khác chữ là lượt chọn sai.
          </p>
          <button
            type="button"
            onClick={() => save(next)}
            disabled={notes.includes(line) || next.length > 6000}
          >
            Ghi phiên vào nháp
          </button>
          {next.length > 6000 && <p>Bỏ một dòng trước khi ghi thêm.</p>}
        </>
      )}
      {notes.length > 0 && (
        <>
          <h3>Phiên đã ghi trong lượt học</h3>
          {notes.map((note, i) => (
            <p key={i}>
              {note}{" "}
              <button
                type="button"
                onClick={() => save(notes.filter((_, j) => j !== i).join("\n"))}
              >
                Bỏ phiên {i + 1}
              </button>
            </p>
          ))}
        </>
      )}
      <small>
        Chỉ đọc tệp đã chọn trên máy. Không nhập vào lịch sử ABX. CSV không chứa
        âm thanh và không chứng minh người nghe, sở thích hay mức thành thạo.
      </small>
    </details>
  );
}
