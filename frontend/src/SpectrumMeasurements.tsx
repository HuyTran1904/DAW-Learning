import { useEffect, useRef, useState } from "react";
import type { BandReport, WaveProof } from "./models";

function interval(report: BandReport) {
  return (
    report.start.toFixed(3) +
    "–" +
    (report.start + report.duration).toFixed(3) +
    " s"
  );
}
function readings(report: BandReport) {
  return report.bands.map(
    (b) =>
      [
        b.low + "–" + b.high + " Hz",
        b.percent === null
          ? "—"
          : b.percent < 0.01 && b.percent > 0
            ? "<0,01%"
            : b.percent.toFixed(2) + "%",
        b.peak_hz === null ? "—" : b.peak_hz.toFixed(2) + " Hz",
      ] as const,
  );
}
export function SpectrumMeasurements({
  file,
  proof,
  saved,
  save,
}: {
  file: File;
  proof: WaveProof;
  saved: string;
  save: (v: string) => void;
}) {
  const [start, setStart] = useState("0");
  const [duration, setDuration] = useState(proof.seconds >= 2 ? "2" : "0.5");
  const [history, update] = useState<BandReport[]>([]);
  const [message, say] = useState("");
  const [busy, wait] = useState(false);
  const pending = useRef<AbortController | null>(null);
  useEffect(() => () => pending.current?.abort(), []);
  async function measure() {
    const t = Number(start),
      len = Number(duration);
    if (
      !start ||
      !duration ||
      !(t >= 0 && len >= 0.5 && len <= 10 && t + len <= proof.seconds + 1e-10)
    ) {
      say("Chọn từ 0,5 đến 10 giây trong WAV. Kết quả cũ vẫn giữ nguyên.");
      return;
    }
    const controller = new AbortController();
    pending.current = controller;
    wait(true);
    say("Đang đo trên máy…");
    try {
      const response = await fetch(
        "/api/v1/self/spectrum?start=" + t + "&duration=" + len,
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
      const data: BandReport = await response.json();
      if (controller.signal.aborted) return;
      update((old) =>
        [
          data,
          ...old.filter(
            (r) => r.start !== data.start || r.duration !== data.duration,
          ),
        ].slice(0, 3),
      );
      say("Đã đo " + interval(data));
    } catch {
      if (!controller.signal.aborted)
        say(
          "Chưa đo được. Kiểm kết nối cục bộ rồi thử lại. Các mốc cũ vẫn giữ nguyên.",
        );
    } finally {
      if (!controller.signal.aborted) wait(false);
    }
  }
  const slot = proof.slot;
  return (
    <details className="spectra91">
      <summary>Đo phổ WAV {slot} · ghi dự đoán trước khi xem</summary>
      <div className="snav">
        <label>
          Bắt đầu (giây)
          <input
            type="number"
            min="0"
            step="0.01"
            disabled={busy}
            value={start}
            onChange={(ev) => setStart(ev.target.value)}
          />
        </label>
        <label>
          Độ dài (giây)
          <input
            type="number"
            min="0.5"
            max="10"
            step="0.01"
            disabled={busy}
            value={duration}
            onChange={(ev) => setDuration(ev.target.value)}
          />
        </label>
        <button type="button" disabled={busy} onClick={measure}>
          Đo đoạn {slot}
        </button>
      </div>
      <p aria-live="polite">{message}</p>
      {history.length > 0 && (
        <>
          <p>
            Ba mốc gần nhất. Mỗi ô ghi tỷ lệ công suất so với toàn phổ và tần số
            mạnh nhất trong dải. Bước lưới {history[0].spacing.toFixed(2)} Hz.
            Chỉ ghi vào nháp khi bạn chọn.
          </p>
          <div className="spectra-scroll">
            <table className={history.length === 3 ? "three-marks" : undefined}>
              <caption>
                Phổ trung bình Welch · WAV {slot} · Mốc tính bằng giây
              </caption>
              <thead>
                <tr>
                  <th scope="col">Dải (Hz)</th>
                  {history.map((h) => (
                    <th scope="col" key={interval(h)}>
                      {interval(h).replace(" s", "")}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {history[0].bands.map((b, i) => (
                  <tr key={b.low}>
                    <th scope="row">
                      {b.low}–{b.high}
                    </th>
                    {history.map((h) => {
                      const [, pct, hz] = readings(h)[i];
                      return (
                        <td key={interval(h)}>
                          {pct}{" "}
                          <span>
                            {history.length === 3 ? "" : "· "}
                            {hz}
                          </span>
                          {h.bands[i].percent !== null && (
                            <meter
                              aria-hidden="true"
                              value={h.bands[i].percent ?? 0}
                              min={0}
                              max={100}
                            />
                          )}
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p>
            Dấu — khi không có số đo. Các dải rộng khác nhau. Bỏ qua đỉnh nếu tỷ
            lệ quá nhỏ để kiểm bằng tai. Phổ chỉ đến{" "}
            {Math.min(proof.rate / 2, 20000)} Hz. Lưới không xác định nốt gốc,
            nguồn gây che hay chỗ cần cắt. Nghe lại cả câu ở cùng mức.
          </p>
          {history.map((h) => {
            const line = [
              "WAV " + slot + " " + proof.digest.slice(0, 10),
              interval(h),
              "Bước " + h.spacing.toFixed(2) + " Hz",
              ...readings(h).map((row) => row.join(" ")),
            ].join(" · ");
            const next = saved ? saved + "\n" + line : line;
            return (
              <button
                type="button"
                key={interval(h)}
                disabled={
                  saved.split("\n").includes(line) || next.length > 6000
                }
                onClick={() => save(next)}
              >
                Ghi phổ {slot} · {interval(h)}
                {next.length > 6000 ? " · hết chỗ, bỏ một phép đo trước" : ""}
              </button>
            );
          })}
        </>
      )}
    </details>
  );
}
