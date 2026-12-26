import { useEffect, useState, useRef } from "react";
import { MixCoach } from "./MixCoach";
import { Link, useSearchParams } from "react-router-dom";
import type { Analysis, Metric, Version, Lesson } from "./models";
import { request } from "./http";

function Metrics({ values, before }: { values: Metric[]; before?: Metric[] }) {
  return (
    <dl className="metrics">
      {values.map(({ name, value }) => {
        const a = before?.find((m) => m.name === name)?.value;
        return (
          <div key={name}>
            <dt>{name}</dt>
            <dd>
              {value == null ? "Không xác định" : Number(value.toFixed(4))}{" "}
              {a != null && value != null && (
                <small>· Δ {(value - a).toFixed(3)}</small>
              )}
            </dd>
          </div>
        );
      })}
    </dl>
  );
}
function Charts({ data }: { data: Analysis }) {
  const points = data.db
    .map((v, i) => (i * 600) / (data.db.length - 1) + "," + -v / 1.6)
    .join(" ");
  return (
    <>
      <h3>Biên độ theo thời gian</h3>
      <svg
        className="plot"
        viewBox="0 0 640 100"
        role="img"
        aria-label="Đỉnh tín hiệu từng vùng"
      >
        {data.envelope.map((a, i) => (
          <line
            key={i}
            x1={(i * 640) / data.envelope.length}
            x2={(i * 640) / data.envelope.length}
            y1={50 - a * 50}
            y2={50 + a * 50}
            stroke="var(--lav)"
            strokeWidth={1.6}
          />
        ))}
      </svg>
      <h3>Phổ công suất</h3>
      <svg
        className="plot"
        viewBox="0 0 600 100"
        role="img"
        aria-label="Phổ Welch"
      >
        <polyline
          fill="none"
          stroke="var(--mint)"
          strokeWidth={2}
          points={points}
        />
      </svg>
      <small>
        Welch · các bin chọn theo khoảng cách log đến {data.frequencies.at(-1)}{" "}
        Hz, sàn −160 dB. Tỷ lệ năng lượng không chỉ định dải cần chỉnh EQ.
      </small>
    </>
  );
}

export function Analyzer({ lessons = [] }: { lessons?: Lesson[] }) {
  const [search] = useSearchParams();
  const [file, choose] = useState<File>(),
    [src, source] = useState(""),
    [data, set] = useState<Analysis>(),
    [busy, wait] = useState(false),
    [status, say] = useState("");
  const [start, at] = useState(0),
    [length, duration] = useState(10),
    [project, name] = useState(""),
    [version, take] = useState("");
  const input = useRef<HTMLInputElement>(null);
  function clearAttachment() {
    measuring.current?.abort();
    measuring.current = null;
    audio.current?.pause();
    if (input.current) input.current.value = "";
    source("");
    choose(undefined);
    set(undefined);
    at(0);
    duration(10);
    name("");
    take("");
    say("");
    selectRange(false);
    wait(false);
  }
  const [epoch, renew] = useState(0);
  const [custom, selectRange] = useState(false);
  const measuring = useRef<AbortController | null>(null);
  useEffect(
    () => () => {
      measuring.current?.abort();
    },
    [],
  );
  const audio = useRef<HTMLAudioElement>(null);
  useEffect(() => {
    if (!file) return;
    const url = URL.createObjectURL(file);
    source(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);
  async function measure(mode: "full" | "end" | "range" | "save") {
    if (!file) return;
    measuring.current?.abort();
    const abort = new AbortController();
    measuring.current = abort;
    renew((n) => n + 1);
    const saving = mode === "save";
    const query =
      saving && data
        ? data.duration === data.total
          ? ""
          : "&start=" + data.start + "&duration=" + data.duration
        : mode === "end"
          ? "&end=true"
          : mode === "range"
            ? "&start=" + start + "&duration=" + length
            : "";
    wait(true);
    say(saving ? "Đang lưu trên máy…" : "Đang đo trên máy…");
    audio.current?.pause();
    try {
      const response = await fetch("/api/v1/analyze?save=" + saving + query, {
        method: "POST",
        signal: abort.signal,
        headers: {
          "x-classroom": "1",
          "x-project": encodeURIComponent(project),
          "x-version": encodeURIComponent(version),
        },
        body: file,
      });
      if (!response.ok) throw Error();
      const result: Analysis = await response.json();
      if (abort.signal.aborted) return;
      selectRange(false);
      set(result);
      at(result.start);
      duration(result.duration);
      if (audio.current) audio.current.currentTime = result.start;
      say(saving ? "Đã lưu phiên bản" : "Đã đo đoạn đã chọn");
    } catch {
      if (abort.signal.aborted) return;
      say(
        saving
          ? "Chưa lưu được. Kiểm tra tên và phiên bản trùng."
          : "Không đo được. Kiểm tra định dạng, thời lượng và giới hạn đoạn.",
      );
      if (!saving) set(undefined);
    } finally {
      if (measuring.current === abort) wait(false);
    }
  }
  function play() {
    if (!audio.current || !data) return;
    window.dispatchEvent(new Event("stopcoach"));
    audio.current.currentTime = data.start;
    void audio.current
      .play()
      .catch(() => say("Trình duyệt không phát được định dạng này."));
  }
  return (
    <>
      <Link to="/studio">← Studio</Link>
      <h1 className="studioTitle">Phân tích âm thanh</h1>
      <p>
        WAV, FLAC hoặc MP3 được hỗ trợ trên máy · tối đa 96 MiB, 300 giây. Tệp
        dài được đo theo đoạn. Âm thanh ở lại trên máy.
      </p>
      <fieldset
        className="room dropAudio"
        disabled={busy}
        onDragOver={(e) => {
          e.preventDefault();
        }}
        onDrop={(e) => {
          e.preventDefault();
          if (busy || !input.current) return;
          if (
            e.dataTransfer.files.length !== 1 ||
            !/\.(wav|mp3|flac)$/i.test(e.dataTransfer.files[0].name)
          ) {
            say("Kéo một tệp WAV, MP3 hoặc FLAC vào đây.");
            return;
          }
          input.current.files = e.dataTransfer.files;
          input.current.dispatchEvent(new Event("change", { bubbles: true }));
        }}
      >
        <label>
          Chọn âm thanh · hoặc kéo thả vào đây
          <input
            aria-label="Chọn âm thanh"
            ref={input}
            type="file"
            accept=".wav,.flac,.mp3"
            onChange={(e) => {
              selectRange(false);
              renew((n) => n + 1);
              audio.current?.pause();
              const f = e.target.files?.[0];
              set(undefined);
              source("");
              choose(undefined);
              at(0);
              duration(10);
              say("");
              if (f && f.size <= 96 * 1024 * 1024 && f.size) choose(f);
              else say("Tệp trống hoặc quá 96 MiB.");
            }}
          />
        </label>
        {file && (
          <>
            <div className="tools">
              <button onClick={() => measure("full")}>Đo âm thanh</button>
              <button onClick={() => measure("end")}>Đo 10 giây cuối</button>
            </div>
            <div className="tools">
              <label>
                Từ giây
                <input
                  type="number"
                  min={0}
                  step={0.1}
                  value={start}
                  onChange={(e) => {
                    selectRange(true);
                    say("Chọn Đo đoạn để dùng mốc mới.");
                    renew((n) => n + 1);
                    audio.current?.pause();
                    set(undefined);
                    at(+e.target.value);
                  }}
                />
              </label>
              <label>
                Độ dài (giây)
                <input
                  type="number"
                  min={0.5}
                  step={0.5}
                  value={length}
                  onChange={(e) => {
                    selectRange(true);
                    say("Chọn Đo đoạn để dùng mốc mới.");
                    renew((n) => n + 1);
                    audio.current?.pause();
                    set(undefined);
                    duration(+e.target.value);
                  }}
                />
              </label>
              <button onClick={() => measure("range")}>Đo đoạn</button>
            </div>
          </>
        )}
      </fieldset>
      <p role="status">{status}</p>
      {busy && !status.includes("lưu") && (
        <button
          onClick={() => {
            measuring.current?.abort();
            wait(false);
            say("Đã hủy đo");
          }}
        >
          Hủy đo
        </button>
      )}
      <div hidden={busy || custom}>
        <MixCoach
          lessons={lessons}
          openHistory={search.get("history") === "1"}
          epoch={epoch}
          clearAttachment={clearAttachment}
          file={file}
          data={data}
          stop={() => audio.current?.pause()}
        />
      </div>
      {src && (
        <audio
          ref={audio}
          src={src}
          preload="metadata"
          onTimeUpdate={(e) => {
            if (
              data &&
              e.currentTarget.currentTime >= data.start + data.duration
            )
              e.currentTarget.pause();
          }}
        />
      )}
      {data && (
        <>
          <b>
            {data.format} · {data.start.toFixed(3)}–
            {(data.start + data.duration).toFixed(3)} s /{" "}
            {data.total.toFixed(3)} s
          </b>
          <div className="tools">
            <button onClick={play}>Nghe đoạn đã đo</button>
            <button onClick={() => audio.current?.pause()}>Dừng</button>
          </div>
          <section>
            <h3>{data.title}</h3>
            <p>{data.evidence}</p>
            <p>{data.limitation}</p>
            <p>{data.action}</p>
            <small>
              {data.loudness} LUFS của một đoạn không đại diện toàn bài.
            </small>
          </section>
          <Metrics values={data.metrics} />
          <Charts data={data} />
          <section>
            <h3>Lưu số đo</h3>
            <p>
              Thư viện giữ tên, số đo và mã kiểm tra tín hiệu. Không lưu tệp âm
              thanh.
            </p>
            <label>
              Tên dự án
              <input
                value={project}
                maxLength={100}
                onChange={(e) => name(e.target.value)}
              />
            </label>
            <label>
              Phiên bản
              <input
                value={version}
                maxLength={100}
                onChange={(e) => take(e.target.value)}
              />
            </label>
            <button
              disabled={busy || !project.trim() || !version.trim()}
              onClick={() => measure("save")}
            >
              Lưu phiên bản
            </button>
            <p>{status}</p>
            <Link to="/studio/history">Lịch sử dự án →</Link>
          </section>
        </>
      )}
    </>
  );
}
export function History({ latest = false }: { latest?: boolean }) {
  const [items, set] = useState<Version[]>(),
    [params, change] = useSearchParams(),
    [error, fail] = useState(false);
  function load() {
    request<Version[]>("versions")
      .then(set)
      .catch(() => fail(true));
  }
  useEffect(load, []);
  if (!items)
    return error ? <button onClick={load}>Thử tải lại lịch sử</button> : null;
  const b = items.find((i) => i.id === Number(params.get("b"))) || items[0];
  if (latest)
    return b ? (
      <Link className="row" to={"/studio/history?b=" + b.id}>
        Bản xuất gần nhất · {b.project} / {b.version}
      </Link>
    ) : null;
  const options = items.filter(
    (i) => i.id !== b?.id && i.project === b?.project,
  );
  const a = options.find((i) => i.id === Number(params.get("a")));
  return (
    <>
      <Link to="/studio">← Studio</Link>
      <h1>Lịch sử dự án</h1>
      {!b ? (
        <Link to="/studio/analyze">Chưa có phiên bản. Đo tệp đầu tiên →</Link>
      ) : (
        <>
          <label>
            Bản B
            <select
              value={b.id}
              onChange={(e) => change({ b: e.target.value })}
            >
              {items.map((i) => (
                <option key={i.id} value={i.id}>
                  {i.project} / {i.version}
                </option>
              ))}
            </select>
          </label>
          <label>
            So với A
            <select
              value={a?.id || ""}
              onChange={(e) => change({ b: String(b.id), a: e.target.value })}
            >
              <option value="">Chỉ xem bản B</option>
              {options.map((i) => (
                <option key={i.id} value={i.id}>
                  {i.version}
                </option>
              ))}
            </select>
          </label>
          <p>
            {b.saved} UTC · Δ là B trừ A. Chỉ so cùng vùng và nguồn. Cân mức rồi
            nghe lại trước khi nhận xét.
          </p>
          <Metrics values={b.metrics} before={a?.metrics} />
        </>
      )}
    </>
  );
}
