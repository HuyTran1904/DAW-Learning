import { claimPlayback, observePlayback } from "./playbackFocus";
import { Link } from "react-router-dom";
import { useEffect, useRef, useState } from "react";
import { request } from "./http";
import type { Pair, Trial, Log } from "./models";
import { saveBlob } from "./song";

type Letter = "A" | "B";
type Source = Letter | "X";
type Buffers = { A: AudioBuffer; B: AudioBuffer };

export function Compare() {
  const [files, choose] = useState<(File | undefined)[]>([]),
    [status, say] = useState(""),
    [busy, wait] = useState(false);
  const [log, list] = useState<Log[]>([]),
    [trial, set] = useState<Trial>(),
    [heard, mark] = useState<Source[]>([]),
    [active, signal] = useState<Source>();
  const [score, show] = useState<number>();
  const ctx = useRef<AudioContext | null>(null),
    node = useRef<AudioBufferSourceNode | null>(null),
    buffers = useRef<Buffers | null>(null),
    start = useRef(0);
  function refresh() {
    request<Log[]>("abx")
      .then(list)
      .catch(() => say("Không đọc được lịch sử"));
  }
  function stop() {
    node.current?.stop();
    node.current?.disconnect();
    node.current = null;
    signal(undefined);
  }
  useEffect(() => {
    refresh();
    const release = observePlayback(node, stop);
    window.addEventListener("blur", stop);
    return () => {
      release();
      window.removeEventListener("blur", stop);
      stop();
      void ctx.current?.close();
    };
  }, []);
  async function prepare(form: FormData) {
    const [a, b] = files;
    if (
      !a ||
      !b ||
      ![a, b].every((f) => f.size > 0 && f.size <= 96 * 1024 * 1024)
    ) {
      say("Chọn hai tệp hợp lệ, tối đa 96 MiB mỗi tệp.");
      return;
    }
    wait(true);
    stop();
    show(undefined);
    mark([]);
    say("Đang chuẩn bị đoạn nghe…");
    try {
      const audio = (ctx.current ??= new AudioContext());
      await audio.resume();
      const params = new URLSearchParams({
        split: String(a.size),
        a: String(form.get("a")),
        b: String(form.get("b")),
        length: String(form.get("length")),
        match: String(form.has("match")),
      });
      const r = await fetch("/api/v1/pair?" + params, {
        method: "POST",
        headers: { "x-classroom": "1" },
        body: new Blob([a, b]),
      });
      if (!r.ok) throw Error();
      const pair: Pair = await r.json();
      const decode = (s: string) =>
        audio.decodeAudioData(
          Uint8Array.from(atob(s), (x) => x.charCodeAt(0)).buffer,
        );
      const [A, B] = await Promise.all([decode(pair.a), decode(pair.b)]);
      buffers.current = { A, B };
      set({
        metric: form.get("metric") as Trial["metric"],
        cue: pair.cue,
        token: crypto.randomUUID(),
        choices: [],
        actual: Array.from(crypto.getRandomValues(new Uint8Array(8)), (v) =>
          v % 2 ? "A" : "B",
        ),
      });
      say("");
    } catch {
      say("Không mở được cặp. Chọn đoạn 0,5–8 giây nằm trong cả hai tệp.");
    } finally {
      wait(false);
    }
  }
  function play(source: Source) {
    if (!ctx.current || !trial || !buffers.current) return;
    const audio = ctx.current;
    claimPlayback(node);
    void audio.resume().catch(() => {
      if (node.current === next) {
        stop();
        say("Kiểm tra thiết bị và bấm nghe lại.");
      }
    });
    const offset = node.current
      ? (audio.currentTime - start.current) % trial.cue.duration
      : 0;
    stop();
    const buffer =
      buffers.current[
        source === "X" ? trial.actual[trial.choices.length] : source
      ];
    const next = audio.createBufferSource();
    next.buffer = buffer;
    next.loop = true;
    next.connect(audio.destination);
    start.current = audio.currentTime - offset;
    next.start(0, offset);
    node.current = next;
    signal(source);
    mark([...new Set([...heard, source])]);
  }
  async function save(t: Trial) {
    wait(true);
    try {
      show(await request<number>("abx", "POST", t));
      say("Đã lưu phiên nghe");
      refresh();
    } catch {
      say("Chưa lưu được kết quả. Thử lại.");
    } finally {
      wait(false);
    }
  }
  function answer(choice: Letter) {
    if (!trial) return;
    stop();
    mark([]);
    const next = { ...trial, choices: [...trial.choices, choice] };
    set(next);
    if (next.choices.length === 8) void save(next);
  }
  async function load(file: File) {
    try {
      if (file.size > 8192) throw Error();
      const r = await fetch("/api/v1/abx/import", {
        method: "POST",
        headers: { "x-classroom": "1" },
        body: file,
      });
      if (!r.ok) throw Error();
      say(
        (await r.json()) ? "Đã nhập phiên nghe" : "Phiên đã có trong lịch sử",
      );
      refresh();
    } catch {
      say("CSV cần đủ 8 lượt hợp lệ và tối đa 8 KiB.");
    }
  }
  return (
    <>
      <Link to="/studio">← Studio</Link>
      <h1>Đối chiếu A/B và ABX</h1>
      {!trial ? (
        <form
          onSubmit={(e) => {
            e.preventDefault();
            void prepare(new FormData(e.currentTarget));
          }}
        >
          <p>
            Chọn cùng một câu nhạc từ hai bản xuất. Đổi đúng một thông số để dễ
            nhận ra khác biệt.
          </p>
          <fieldset className="room" disabled={busy}>
            {["A", "B"].map((letter, i) => (
              <section key={letter}>
                <label>
                  Tệp {letter}
                  <input
                    type="file"
                    required
                    accept=".wav,.flac,.mp3"
                    onChange={(e) => {
                      const next = [...files];
                      next[i] = e.target.files?.[0];
                      choose(next);
                    }}
                  />
                </label>
                <label>
                  Mốc {letter} (giây)
                  <input
                    name={letter.toLowerCase()}
                    type="number"
                    step=".01"
                    min={0}
                    defaultValue={0}
                    required
                  />
                </label>
              </section>
            ))}
            <label>
              Độ dài chung (giây)
              <input
                type="number"
                name="length"
                min={0.5}
                max={8}
                step=".01"
                required
                defaultValue={2}
              />
            </label>
            <label>
              Nghe theo
              <select name="metric">
                <option value="rms">Tương phản động</option>
                <option value="crest">Attack</option>
                <option value="bass">Âm sắc</option>
                <option value="side">Mono và stereo</option>
              </select>
            </label>
            <label className="check">
              <input name="match" type="checkbox" defaultChecked />
              Cân loudness khi có đủ dữ liệu
            </label>
            <button className="cta">Chuẩn bị nghe</button>
          </fieldset>
        </form>
      ) : (
        <section className="abxConsole">
          <div className="abxHeader">
            <b>
              {trial.cue.duration} GIÂY ·{" "}
              {trial.cue.matched ? "ĐÃ CÂN LOUDNESS" : "MỨC GỐC"}
            </b>
            <div className="abxDots" aria-hidden="true">
              {Array.from({ length: 8 }, (_, idx) => (
                <span
                  key={idx}
                  className={
                    "abxDot" +
                    (idx < trial.choices.length
                      ? " done"
                      : idx === trial.choices.length && trial.choices.length < 8
                        ? " current"
                        : "")
                  }
                >
                  {idx + 1}
                </span>
              ))}
            </div>
          </div>
          {trial.choices.length < 8 ? (
            <>
              <h3>Lượt {trial.choices.length + 1} / 8</h3>
              <p>
                Nghe A, B và X rồi chọn đoạn trùng với X. Khi đổi bản, nhạc giữ
                cùng vị trí.
              </p>
              <div className="abxCurtain" aria-hidden="true">
                {(["A", "B", "X"] as const).map((src) => (
                  <div
                    key={src}
                    className={
                      "curtainOrb" +
                      (active === src ? " playing" : "") +
                      (heard.includes(src) ? " heard" : "")
                    }
                  >
                    <strong>{src}</strong>
                    <small>{heard.includes(src) ? "Đã nghe" : "Chờ phát"}</small>
                  </div>
                ))}
              </div>
              <div className="tools">
                {(["A", "B", "X"] as const).map((source) => (
                  <button
                    key={source}
                    aria-pressed={active === source}
                    className={active === source ? "on" : ""}
                    onClick={() => play(source)}
                  >
                    Nghe {source}
                  </button>
                ))}
                <button onClick={stop}>Dừng</button>
              </div>
              <div className="tools">
                {(["A", "B"] as const).map((letter) => (
                  <button
                    disabled={heard.length < 3}
                    key={letter}
                    onClick={() => answer(letter)}
                  >
                    X là {letter}
                  </button>
                ))}
              </div>
            </>
          ) : score === undefined ? (
            <button disabled={busy} onClick={() => save(trial)}>
              Thử lưu lại
            </button>
          ) : (
            <>
              <p>
                Đúng {score}/8 lượt. Một phiên chưa xác nhận kỹ năng. Hãy thử
                lại với câu nhạc khác ở cùng mức nghe.
              </p>
              <details>
                <summary>Nghe lại và đối chiếu 8 lượt</summary>
                <p>
                  X dùng cùng đoạn âm thanh với bản đúng của mỗi lượt. Đối chiếu
                  ở cùng vị trí, không suy ra bản nào hay hơn.
                </p>
                <div className="tools">
                  {(["A", "B"] as const).map((k) => (
                    <button key={k} onClick={() => play(k)}>
                      Phát lại {k}
                    </button>
                  ))}
                  <button onClick={stop}>Dừng nghe lại</button>
                </div>
                {trial.actual.map((k, i) => (
                  <p key={i}>
                    Lượt {i + 1} · chọn {trial.choices[i]} · X trùng {k}{" "}
                    <button onClick={() => play(k)}>Nghe X lượt {i + 1}</button>
                  </p>
                ))}
              </details>
            </>
          )}
          <button
            disabled={busy}
            onClick={() => {
              stop();
              buffers.current = null;
              set(undefined);
              choose([]);
              say("");
            }}
          >
            Chọn cặp khác
          </button>
        </section>
      )}
      <p role="status">{status}</p>
      {!trial && (
        <>
          <h3>Phiên đã lưu</h3>
          <label>
            Nhập CSV ABX
            <input
              type="file"
              accept=".csv"
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) void load(f);
              }}
            />
          </label>
        </>
      )}
      {(!trial || score !== undefined) &&
        log.map((entry) => (
          <div className="row" key={entry.token}>
            <span>
              {entry.saved.slice(0, 10)} · {entry.score}/8 · {entry.origin}
            </span>
            <button
              onClick={() =>
                saveBlob(new Blob([entry.csv], { type: "text/csv" }), "abx.csv")
              }
            >
              Xuất CSV
            </button>
          </div>
        ))}
    </>
  );
}
