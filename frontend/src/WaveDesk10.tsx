import { useState } from "react";
import type { DeepLesson } from "./models";
import type { Clip } from "./comparison10";
import { SyncedPlayer } from "./SyncedPlayer";
import {
  openWave,
  excerpt,
  windowStats,
  dbfs,
  secondsOf,
  type WaveSource,
} from "./wavWindow10";
import "./sound10.css";
import "./ear10.css";

type Loaded = {
  pair: [Clip, Clip];
  stats: ReturnType<typeof windowStats>[];
  seconds: number;
};
const message = (err: unknown) =>
  err instanceof Error
    ? err.message
    : "Không đọc được tệp. Chọn lại bản WAV trên máy.";
const msFloor = (n: number) => Math.floor(n * 1000 + 1e-8) / 1000;
const lockedLevels = new Set([
  "Z01.08",
  "Z02.10",
  "F05.05",
  "F05.10",
  "I05.02",
  "I05.09",
  "I05.10",
  "I06.03",
  "I06.04",
  "A06.03",
  "A06.05",
  "A07.01",
  "A07.04",
  "A07.09",
  "A07.10",
  "R05.06",
]);

export function WaveDesk({ d }: { d: DeepLesson }) {
  const triple =
    d.media === "triple" || d.media === "revision" || d.required.includes("C");
  const [mode, select] = useState(d.media === "single" ? "AA" : "AB");
  const [files, store] = useState<Record<string, WaveSource & { file: File }>>(
    {},
  );
  const [times, setTimes] = useState(["0", "0"]);
  const [duration, setDuration] = useState("4");
  const [result, show] = useState<Loaded>();
  const [error, fail] = useState("");
  const [busy, wait] = useState(false);
  const sources = Array.from(mode, (k) => files[k]);
  const preserve = lockedLevels.has(d.id);
  const maxDuration = Math.min(
    12,
    ...sources.filter(Boolean).map((w) => msFloor(secondsOf(w))),
  );
  function clear() {
    show(undefined);
    fail("");
  }
  function reset(
    next: string,
    bank: Record<string, WaveSource & { file: File }>,
  ) {
    clear();
    select(next);
    const t = Math.min(
      4,
      ...Array.from(next, (k) => (bank[k] ? msFloor(secondsOf(bank[k])) : 4)),
      next === "AA" && bank.A
        ? Math.max(0.25, msFloor(secondsOf(bank.A) / 2))
        : 4,
    );
    setDuration(String(t));
    setTimes([
      "0",
      next === "AA" && bank.A ? String(msFloor(secondsOf(bank.A) - t)) : "0",
    ]);
  }
  async function load(k: string, file?: File) {
    clear();
    const bank = { ...files };
    delete bank[k];
    wait(true);
    try {
      if (file) bank[k] = { ...(await openWave(file)), file };
      store(bank);
      reset(mode, bank);
    } catch (err) {
      store(bank);
      fail(k + " · " + message(err));
    } finally {
      wait(false);
    }
  }
  async function prepare() {
    clear();
    wait(true);
    try {
      const seconds = Number(duration);
      if (seconds > maxDuration)
        throw Error("Rút ngắn đoạn nghe hoặc chọn tệp dài hơn.");
      if (times.some((t) => !t.trim())) throw Error("Điền cả hai mốc bắt đầu.");
      const pair = await Promise.all([
        excerpt(sources[0], Number(times[0]), seconds),
        excerpt(sources[1], Number(times[1]), seconds),
      ]);
      show({ pair, seconds, stats: pair.map(windowStats) });
    } catch (err) {
      fail(message(err));
    } finally {
      wait(false);
    }
  }
  return (
    <div className="desk10">
      <h3>So đoạn WAV trên máy</h3>
      <p>
        Chọn tệp bạn được phép dùng. Chỉ đọc đoạn cần nghe trong thẻ này. Rời
        bước sẽ bỏ lựa chọn, không nộp bài.
      </p>
      <fieldset disabled={busy}>
        <label>
          Đối chiếu
          <select value={mode} onChange={(e) => reset(e.target.value, files)}>
            <option value="AA">Hai mốc cùng tệp A</option>
            <option value="AB">Hai tệp A và B</option>
            {triple && (
              <>
                <option value="AC">Hai tệp A và C</option>
                <option value="BC">Hai tệp B và C</option>
              </>
            )}
          </select>
        </label>
        <div className="files10">
          {Array.from(triple ? "ABC" : "AB", (k) => (
            <label
              key={k}
              style={mode.includes(k) ? undefined : { display: "none" }}
            >
              WAV {k}
              <input
                aria-label={"WAV " + k}
                type="file"
                accept=".wav,audio/wav"
                onChange={(e) => void load(k, e.target.files?.[0])}
              />
              {files[k] && (
                <small>
                  {secondsOf(files[k]).toFixed(3)} s · {files[k].rate} Hz ·{" "}
                  {files[k].channels} kênh ·{" "}
                  {files[k].floating ? "float" : "PCM"} {files[k].bytes * 8} bit
                </small>
              )}
            </label>
          ))}
        </div>
        <div className="offsets10">
          {sources.map((source, i) => (
            <div key={i}>
              <label>
                {"AB"[i]} nghe từ tệp {mode[i]} (s)
                <input
                  type="number"
                  disabled={!source}
                  step="any"
                  min="0"
                  max={
                    source
                      ? msFloor(secondsOf(source) - Number(duration))
                      : undefined
                  }
                  value={times[i]}
                  onChange={(e) => {
                    clear();
                    setTimes(
                      times.map((v, j) => (j === i ? e.target.value : v)),
                    );
                  }}
                />
              </label>
              <button
                disabled={
                  !source || Number(duration) > maxDuration || !Number(duration)
                }
                onClick={() => {
                  clear();
                  setTimes(
                    times.map((v, j) =>
                      i === j
                        ? String(msFloor(secondsOf(source) - Number(duration)))
                        : v,
                    ),
                  );
                }}
              >
                Cuối tệp {mode[i]} → {"AB"[i]}
              </button>
            </div>
          ))}
          <label>
            Độ dài (s)
            <input
              type="number"
              step="any"
              min=".25"
              max={maxDuration}
              value={duration}
              onChange={(e) => {
                clear();
                setDuration(e.target.value);
              }}
            />
            <small>0,25 – {maxDuration} s</small>
          </label>
        </div>
        <button
          className="action10"
          disabled={sources.some((s) => !s)}
          onClick={() => void prepare()}
        >
          Mở hai đoạn
        </button>
      </fieldset>
      {busy && <p role="status">Đang đọc WAV…</p>}
      {error && <p role="alert">{error}</p>}
      {result && (
        <>
          <p>
            {mode === "AA"
              ? "A và B là hai mốc trên cùng bản."
              : "A và B trên máy nghe lần lượt là tệp " +
                mode[0] +
                " và " +
                mode[1] +
                "."}{" "}
            {preserve
              ? "Giữ chênh mức gốc."
              : "Tắt Cân RMS nếu cần nghe chênh mức gốc."}{" "}
            {result.stats.some((s) => !s.peak) &&
              "Có đoạn im hoàn toàn. Kiểm tra đúng mốc trước khi tăng mức nghe."}
          </p>
          <SyncedPlayer
            pair={result.pair}
            seconds={result.seconds}
            preserve={preserve}
            ceiling={0.9 / Math.max(0.9, ...result.stats.map((s) => s.peak))}
            explain={d.recheck}
          />
          <details>
            <summary>Đo hai đoạn gốc</summary>
            {result.stats.map((s, i) => (
              <p key={i}>
                <b>{"AB"[i]} · </b>Đỉnh {dbfs(s.peak)} · RMS {dbfs(s.rms)} ·{" "}
                {s.first === null
                  ? "Không vượt −60 dBFS"
                  : "Trước tiếng " +
                    s.first.toFixed(3) +
                    " s · Sau tiếng " +
                    s.tail!.toFixed(3) +
                    " s"}
              </p>
            ))}
            <p>
              Đo trước khi cân RMS và hạ chung hai bản nếu đỉnh mẫu vượt 0,9.
              Mốc tính từ hai mép đoạn tới mẫu vượt −60 dBFS ở bất kỳ kênh nào.
              Nhiễu có thể làm sai mốc. RMS không cho biết bạn nghe to đến đâu.
              Hãy nghe lại hai mép ở mức nhỏ.
            </p>
          </details>
        </>
      )}
    </div>
  );
}
