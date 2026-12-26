import { VoiceLab } from "./VoiceLab";
import { localVoice, vocalTasks, type Task } from "./vocal10";
import { useMemo, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { guides, manual } from "./flGuides";
import {
  trials,
  exercise,
  preserve,
  type Trial,
  type Context,
} from "./trials10";
import { SyncedPlayer } from "./SyncedPlayer";
import { inspectPcm } from "./pcm10";
import "./sound10.css";
import "./guide10.css";

function Board({ index }: { index: number }) {
  const [name, path, nodes, steps, warning] = guides[index];
  const [at, focus] = useState(0);
  return (
    <div className="diagram10">
      <div className="chain10">
        {nodes.split("|").map((s, n) => (
          <button key={n} aria-pressed={at === n} onClick={() => focus(n)}>
            {n + 1} · {s}
          </button>
        ))}
      </div>
      <p aria-live="polite">{steps.split("|")[at]}</p>
      <details>
        <summary>Lỗi thường gặp · {name}</summary>
        <p>{warning}</p>
        <a
          href={manual + path + ".htm"}
          target="_blank"
          rel="noopener noreferrer"
        >
          Sổ tay Image-Line ↗
        </a>
      </details>
    </div>
  );
}
export default function GuideLab() {
  const [params] = useSearchParams();
  const initialVoice = (Object.keys(vocalTasks) as Task[]).find(
    (task) => task === params.get("voice"),
  );
  const initialTrial = (Object.keys(trials) as Trial[]).find(
    (task) => task === params.get("trial"),
  );
  const [voice, toggle] = useState(!!initialVoice);
  const start = guides.findIndex((g) => g[0] === params.get("topic"));
  const [index, choose] = useState(Math.max(start, 0));
  const [trial, pick] = useState<Trial>(initialTrial ?? guides[index][5]);
  const [mode, select] = useState<Context>("Nhạc cụ");
  const [subtle, adjust] = useState(false);
  const [vocal, set] = useState<Float32Array>();
  const [notice, say] = useState("");
  const version = useRef(0);
  const simple = [
    "Kick và bass",
    "Sidechain",
    "Swing",
    "Groove",
    "Thời điểm",
    "Lực gõ",
    "Mức giọng",
  ].includes(trial);
  const context = mode === "Tín hiệu" && simple ? "Nhạc cụ" : mode;
  const pair = useMemo(
    () =>
      trial === "Mức giọng" && !vocal
        ? null
        : exercise(trial, context, subtle, vocal),
    [trial, context, subtle, vocal],
  );
  function change(t: Trial) {
    version.current++;
    set(undefined);
    say("");
    pick(t);
    adjust(false);
  }
  async function load(file?: File) {
    const id = ++version.current;
    set(undefined);
    say("");
    if (!file) return;
    try {
      say("Đang đọc WAV trên máy…");
      const x = await localVoice(file);
      if (id !== version.current) return;
      set(x);
      say("Đã đọc hai giây đầu, gộp mono. Bạn tự xác nhận đây là giọng riêng.");
    } catch {
      if (id === version.current)
        say(
          "Chọn WAV mono hoặc stereo có tín hiệu trong hai giây đầu, tối đa 12 MB.",
        );
    }
  }
  return (
    <div className="guide10 lab10">
      <Link to="/studio">← Studio</Link>
      <h1>Thực hành FL Studio</h1>
      {!voice && (
        <div className="transport10">
          <label>
            Sơ đồ{" "}
            <select
              value={index}
              onChange={(e) => {
                const i = +e.target.value;
                choose(i);
                change(guides[i][5]);
              }}
            >
              {guides.map(([name], i) => (
                <option key={name} value={i}>
                  {name}
                </option>
              ))}
            </select>
          </label>
          <small>Mô phỏng thao tác · không điều khiển FL Studio</small>
        </div>
      )}
      <div className="transport10">
        <button aria-pressed={!voice} onClick={() => toggle(false)}>
          Sơ đồ và bài nghe
        </button>
        <button
          aria-pressed={voice}
          onClick={() => {
            change(trial);
            toggle(true);
          }}
        >
          So giọng thu của tôi
        </button>
      </div>
      {voice ? (
        <VoiceLab initial={initialVoice} />
      ) : (
        <>
          <Board key={index} index={index} />
          <div className="grid10">
            <section className="source10">
              <h2>Bài nghe liên quan</h2>
              <label>
                So sánh
                <select
                  value={trial}
                  onChange={(e) => change(e.target.value as Trial)}
                >
                  {Object.keys(trials).map((t) => (
                    <option key={t}>{t}</option>
                  ))}
                </select>
              </label>
              <label>
                Bối cảnh
                <select
                  value={context}
                  onChange={(e) => select(e.target.value as Context)}
                >
                  {!simple && <option>Tín hiệu</option>}
                  <option>Nhạc cụ</option>
                  <option>Cùng nền</option>
                </select>
              </label>
              {trial === "Mức giọng" && (
                <>
                  <label>
                    Giọng riêng có quyền sử dụng
                    <input
                      type="file"
                      accept=".wav"
                      onChange={(e) => void load(e.target.files?.[0])}
                    />
                  </label>
                  <p role="status">{notice}</p>
                </>
              )}
              {!["Triệt pha", "Thế hợp âm"].includes(trial) && (
                <label>
                  Khác biệt nhỏ
                  <input
                    type="checkbox"
                    checked={subtle}
                    onChange={(e) => adjust(e.target.checked)}
                  />
                </label>
              )}
              <p>
                Nghe ở mức nhỏ. So A gốc với B thay đổi {trial.toLowerCase()}.
                Chuyển sang X, nghe lại cùng vị trí rồi chọn bản trùng.
              </p>
              <p>
                {preserve(trial)
                  ? "Giữ nguyên chênh lệch mức của bài."
                  : "Cân RMS toàn đoạn, cảm nhận vẫn có thể lệch."}{" "}
                Cùng nền thêm nhịp mô phỏng, không thay thế thử trên bản phối
                thật.
              </p>
              {pair && (
                <details>
                  <summary>Kiểm tín hiệu gốc</summary>
                  {pair.map((p, i) => (
                    <p key={i}>
                      {i ? "B" : "A"} · Đỉnh mẫu{" "}
                      {Math.max(
                        ...p.channels.map((ch) => inspectPcm(ch).peak),
                      ).toFixed(3)}{" "}
                      / 1 · {p.channels[0].length} mẫu mỗi kênh
                    </p>
                  ))}
                </details>
              )}
            </section>
            {pair ? (
              <SyncedPlayer
                key={[trial, subtle, context].join("/")}
                pair={pair}
                preserve={preserve(trial)}
                explain={trials[trial]}
              />
            ) : (
              <p>
                Cần một WAV giọng riêng để so với nhịp. Tệp chỉ đọc tại máy,
                không lưu vào sổ.
              </p>
            )}
          </div>
        </>
      )}
    </div>
  );
}
