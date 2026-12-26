import { useEffect, useRef, useState } from "react";
import type { LevelReport, WaveProof } from "./models";

function format(value: number | null, unit: string) {
  return value === null ? "chưa có số đo" : value.toFixed(2) + " " + unit;
}
function values(r: LevelReport) {
  return [
    ["LUFS tích hợp", format(r.lufs, "LUFS")],
    ["RMS", format(r.rms_dbfs, "dBFS")],
    [
      "Đỉnh mẫu",
      format(r.sample_dbfs, "dBFS") +
        (r.peak_time === null ? "" : " tại " + r.peak_time.toFixed(4) + " s"),
    ],
    ["Crest factor", format(r.crest_db, "dB")],
    ["Đỉnh nội suy 4×", format(r.interpolated_dbfs, "dBFS")],
    ["Mẫu chạm hoặc vượt biên", String(r.rails)],
  ];
}
export function LevelMeasurements({
  file,
  proof,
  saved,
  save,
}: {
  file: File;
  proof: WaveProof;
  saved: string;
  save: (value: string) => void;
}) {
  const maxSeconds =
    Math.floor(
      Math.min(proof.seconds, 11520000 / ((proof.channels ?? 2) * proof.rate)) *
        1000,
    ) / 1000;
  const fullAllowed =
    proof.seconds >= 0.5 &&
    Math.round(proof.seconds * proof.rate) * (proof.channels ?? 2) <= 11520000;
  const [start, setStart] = useState("0");
  const [length, setLength] = useState(
    String(fullAllowed ? proof.seconds : Math.min(10, maxSeconds)),
  );
  const [report, show] = useState<LevelReport>();
  const [message, say] = useState("");
  const [busy, wait] = useState(false);
  const pending = useRef<AbortController | null>(null);
  useEffect(() => () => pending.current?.abort(), []);
  const slot = proof.slot;
  const stale =
    !!report &&
    (!start ||
      !length ||
      Math.abs(Number(start) - report.start) > 1 / proof.rate ||
      Math.abs(Number(length) - report.duration) > 1 / proof.rate);
  async function measure() {
    const t = Number(start),
      duration = Number(length);
    if (
      !start ||
      !length ||
      !(
        t >= 0 &&
        duration >= 0.5 &&
        t + duration <= proof.seconds + 1e-10 &&
        Math.round((t + duration) * proof.rate) - Math.round(t * proof.rate) <=
          Math.floor(11520000 / (proof.channels ?? 2))
      )
    ) {
      return say("Chọn vùng từ 0,5 giây nằm trong WAV và trong giới hạn đo.");
    }
    const controller = new AbortController();
    pending.current = controller;
    wait(true);
    say("Đang đo từ tệp gốc…");
    try {
      const response = await fetch(
        "/api/v1/self/levels?start=" + t + "&duration=" + duration,
        {
          method: "POST",
          headers: { "x-classroom": "1" },
          body: file,
          signal: AbortSignal.any([
            controller.signal,
            AbortSignal.timeout(30000),
          ]),
        },
      );
      if (!response.ok) throw Error();
      const data: LevelReport = await response.json();
      if (!controller.signal.aborted) {
        show(data);
        say("Đã đo WAV " + slot);
      }
    } catch {
      if (!controller.signal.aborted)
        say("Không đo được. Kiểm WAV, kết nối máy hoặc chọn đoạn ngắn hơn.");
    } finally {
      if (!controller.signal.aborted) wait(false);
    }
  }
  const label = report
    ? (report.whole ? "Toàn tệp" : "Chỉ đoạn") +
      " · " +
      report.start.toFixed(3) +
      "–" +
      (report.start + report.duration).toFixed(3) +
      " s"
    : "";
  const line = report
    ? [
        "WAV " + slot + " " + proof.digest.slice(0, 10),
        label,
        ...values(report).map((row) => row.join(" ")),
      ].join(" · ")
    : "";
  const next = saved ? saved + "\n" + line : line;
  return (
    <details className="levels91">
      <summary>Độ lớn và đỉnh · WAV {slot}</summary>
      <p>
        {fullAllowed
          ? "Có thể đo toàn tệp hoặc chọn vùng."
          : proof.seconds < 0.5
            ? "Tệp ngắn hơn 0,5 giây. Chọn đoạn dài hơn."
            : "Đo tối đa " +
              maxSeconds +
              " giây mỗi lần cho tệp này. Không lấy trung bình LUFS từng đoạn làm LUFS toàn bài."}
      </p>
      <div className="snav">
        <label>
          Từ giây
          <input
            type="number"
            min="0"
            step="any"
            disabled={busy}
            value={start}
            onChange={(e) => setStart(e.target.value)}
          />
        </label>
        <label>
          Số giây
          <input
            type="number"
            min=".5"
            step="any"
            disabled={busy}
            value={length}
            onChange={(e) => setLength(e.target.value)}
          />
        </label>
        <button
          type="button"
          disabled={busy || proof.seconds < 0.5}
          onClick={measure}
        >
          Đo mức {slot}
        </button>
      </div>
      <p aria-live="polite">{message}</p>
      {report && (
        <>
          {stale && (
            <p>Đang xem kết quả cũ. Đo lại vùng vừa chọn trước khi ghi.</p>
          )}
          <strong>{label}</strong>
          <dl>
            {values(report).map(([k, v]) => (
              <div key={k}>
                <dt>{k}</dt>
                <dd>{v}</dd>
              </div>
            ))}
          </dl>
          <p>
            Đỉnh nội suy 4× là ước lượng, chưa xác minh dBTP. Số mẫu sát biên
            không chứng minh đã vỡ. Crest factor là chênh đỉnh mẫu và RMS, không
            lấy đỉnh trừ LUFS. Vùng im hoặc dưới ngưỡng đo có thể thiếu số liệu.
          </p>
          <button
            type="button"
            disabled={
              busy ||
              stale ||
              saved.split("\n").includes(line) ||
              next.length > 6000
            }
            onClick={() => save(next)}
          >
            Ghi mức {slot} vào nháp
          </button>
        </>
      )}
      <small>
        Phép đo dùng WAV gốc trước chỉnh mức nghe. Chọn cùng vùng, bù mức nghe
        và so chỗ nhấn với khoảng thở. Không có một đích LUFS cho mọi đề.
      </small>
    </details>
  );
}
