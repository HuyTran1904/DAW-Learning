import { Link, useSearchParams } from "react-router-dom";
import { useEffect, useState } from "react";
import { request } from "./http";
import type { Domain, Question, Comparison } from "./models";

export function Diagnostic({ refresh }: { refresh: () => void }) {
  const [domains, set] = useState<Domain[]>([]),
    [status, say] = useState(""),
    [busy, wait] = useState(false);
  const [params, change] = useSearchParams();
  function load() {
    request<Domain[]>("diagnostic")
      .then(set)
      .catch(() => say("Không tải được khảo sát."));
  }
  useEffect(load, []);
  const d =
    domains.find((x) => x.id === params.get("lesson")) ||
    domains.find((x) => !x.selected) ||
    domains[0];
  if (!d) return <p>{status || "Đang tải…"}</p>;
  async function answer(choice: string) {
    wait(true);
    try {
      await request("lessons/" + d.id + "/answer", "POST", { choice });
      change({ lesson: d.id });
      set(await request<Domain[]>("diagnostic"));
      refresh();
      say("Đã lưu câu trả lời");
    } catch {
      say("Không xác nhận được. Tải lại để kiểm tra.");
    } finally {
      wait(false);
    }
  }
  return (
    <>
      <Link to="/learn">← Hành trình</Link>
      <h1>Khảo sát kiến thức</h1>
      <div className="diagnosticDots" aria-hidden="true">
        {domains.map((item) => (
          <span
            key={item.id}
            className={
              "diagDot" +
              (item.id === d.id ? " active" : "") +
              (item.selected ? (item.correct ? " ok" : " retry") : "")
            }
            title={item.title}
          />
        ))}
      </div>
      <p>
        Đã trả lời {domains.filter((x) => x.selected).length}/{domains.length}{" "}
        câu. Một câu không xác nhận thành thạo.
      </p>
      <label>
        Lĩnh vực
        <select
          value={d.id}
          disabled={busy}
          onChange={(e) => change({ lesson: e.target.value })}
        >
          {domains.map((v) => (
            <option key={v.id} value={v.id}>
              {v.title}
              {v.selected ? " · Đã làm" : ""}
            </option>
          ))}
        </select>
      </label>
      <section>
        <h3>{d.question}</h3>
        {d.options.map((option) => (
          <button
            className="choice"
            aria-pressed={d.selected === option}
            key={option}
            disabled={busy}
            onClick={() => answer(option)}
          >
            {option}
          </button>
        ))}
        <p role="status">{status}</p>
        {d.selected && (
          <>
            <p>
              {d.correct ? "Đáp án đúng." : "Cần ôn lại."} {d.explanation}
            </p>
            <Link to={"/learn/" + d.start}>Mở bài nền để kiểm tra lại →</Link>
          </>
        )}
      </section>
    </>
  );
}

export function Ear() {
  const [params, change] = useSearchParams(),
    [q, set] = useState<Question>(),
    [status, say] = useState(""),
    [busy, wait] = useState(false);
  const topic = params.get("topic") || "Cao độ",
    index = params.get("index");
  const query =
    "?topic=" +
    encodeURIComponent(topic) +
    (index === null ? "" : "&index=" + encodeURIComponent(index));
  useEffect(() => {
    let valid = true;
    set(undefined);
    say("");
    request<Question>("ear" + query)
      .then((v) => {
        if (valid) set(v);
      })
      .catch(() => {
        if (valid) say("Không mở được câu nghe.");
      });
    return () => {
      valid = false;
    };
  }, [query]);
  if (!q)
    return status ? (
      <Link to="/practice">{status} Về Luyện tập</Link>
    ) : (
      <p>Đang tải…</p>
    );
  const past = q.past.find((x) => x.index === q.index);
  async function answer(choice: string) {
    if (!q) return;
    wait(true);
    try {
      const saved = await request<Question>("ear", "POST", {
        choice,
        topic: q.topic,
        index: q.index,
      });
      set(saved);
      change({ topic: q.topic, index: String(q.index) });
    } catch {
      say("Câu đã thay đổi hoặc chưa lưu được. Mở lại để kiểm tra.");
    } finally {
      wait(false);
    }
  }
  const audio =
    "/api/v1/ear/audio?topic=" +
    encodeURIComponent(q.topic) +
    "&index=" +
    q.index;
  return (
    <>
      <Link to="/practice">← Luyện tập</Link>
      <h1>Luyện tai</h1>
      <label>
        Chủ đề
        <select
          disabled={busy}
          value={topic}
          onChange={(e) => change({ topic: e.target.value })}
        >
          {q.topics.map((t) => (
            <option key={t}>{t}</option>
          ))}
        </select>
      </label>
      <section className="lesson">
        <b>
          CÂU {q.index + 1} · MỨC {q.level + 1}
        </b>
        <p>{q.prompt}</p>
        <audio
          key={audio}
          src={audio}
          controls
          preload="metadata"
          aria-label="Nghe câu hỏi"
        />
        {past ? (
          <>
            <p>
              Bạn chọn {past.selected}. Đáp án · {past.correct}
            </p>
            <p>{q.explanation}</p>
            <small>
              Tín hiệu tổng hợp chỉ kiểm tra tình huống này. Thử lại trên nhạc
              cụ của bạn.
            </small>
            <a href={audio} download="ear.wav">
              Tải WAV
            </a>
            <button className="cta" onClick={() => change({ topic })}>
              Câu tiếp theo
            </button>
          </>
        ) : (
          q.options.map((choice) => (
            <button
              key={choice}
              className="choice"
              disabled={busy}
              onClick={() => answer(choice)}
            >
              {choice}
            </button>
          ))
        )}
        <p role="status">{status}</p>
      </section>
      <Link to={"/learn/" + q.skill}>Mở bài liên quan →</Link>
      <details>
        <summary>Lịch sử chủ đề · {q.past.length}</summary>
        {q.past.map((p) => (
          <button
            className="choice"
            key={p.index}
            onClick={() => change({ topic, index: String(p.index) })}
          >
            Câu {p.index + 1} · {p.selected === p.correct ? "Đúng" : "Ôn lại"}
          </button>
        ))}
      </details>
      <h3>Gợi ý luyện xen kẽ</h3>
      {q.suggested.map((t) => (
        <Link
          key={t}
          className="row"
          to={"/practice/ear?topic=" + encodeURIComponent(t)}
        >
          {t}
        </Link>
      ))}
    </>
  );
}

export function Stems() {
  const [data, set] = useState<Comparison>(),
    [status, say] = useState(""),
    [urls, link] = useState<string[]>([]),
    [files, choose] = useState<File[]>([]);
  useEffect(() => {
    const items = files.map((f) => URL.createObjectURL(f));
    link(items);
    return () => items.forEach((x) => URL.revokeObjectURL(x));
  }, [files]);
  async function analyze() {
    set(undefined);
    say("Đang đo…");
    if (
      files.length < 2 ||
      files.length > 9 ||
      files.some((f) => !f.size || f.size > 32 * 1024 ** 2) ||
      files.reduce((s, f) => s + f.size, 0) > 96 * 1024 ** 2
    ) {
      say("Kiểm tra số lượng và dung lượng tệp.");
      return;
    }
    try {
      const r = await fetch(
        "/api/v1/stems?sizes=" + files.map((f) => f.size).join(","),
        {
          method: "POST",
          headers: { "x-classroom": "1" },
          body: new Blob(files),
        },
      );
      if (!r.ok) throw Error();
      set(await r.json());
      say("Đã đo các stem");
    } catch {
      say(
        "Kiểm tra tệp và thời lượng. Mỗi stem tối đa 11,52 triệu mẫu gộp kênh.",
      );
    }
  }
  const lengths = data?.stems.map((s) => s.duration) || [];
  return (
    <>
      <Link to="/studio">← Studio</Link>
      <h1>Phân tích stem</h1>
      <p>Chọn 2–9 bè cùng điểm xuất. Tối đa 32 MiB mỗi tệp, tổng 96 MiB.</p>
      <label>
        Chọn các bè
        <input
          type="file"
          multiple
          accept=".wav,.flac,.mp3"
          disabled={status === "Đang đo…"}
          onChange={(e) => {
            choose(Array.from(e.target.files || []));
            set(undefined);
            say("");
          }}
        />
      </label>
      <button
        className="cta"
        disabled={status === "Đang đo…"}
        onClick={analyze}
      >
        Phân tích các bè
      </button>
      <p role="status">{status}</p>
      {data && (
        <>
          {Math.max(...lengths) - Math.min(...lengths) > 0.05 && (
            <p>Thời lượng lệch trên 50 ms. Kiểm tra lại vùng xuất.</p>
          )}
          {data.stems.map((s, i) => (
            <section className="lesson" key={s.name}>
              <b>
                {s.name} · {files[i].name}
              </b>
              <p>
                {s.duration.toFixed(3)} s · Peak {s.peak?.toFixed(2) ?? "−∞"}{" "}
                dBFS · RMS {s.rms?.toFixed(2) ?? "−∞"} dBFS ·{" "}
                {s.lufs?.toFixed(1) ?? "—"} LUFS
              </p>
              <div className="stemMeterRow" aria-hidden="true">
                <div className="stemBar">
                  <small>Peak</small>
                  <span>
                    <i
                      style={{
                        width: `${s.peak != null ? Math.max(4, Math.min(100, ((s.peak + 60) / 60) * 100)) : 0}%`,
                      }}
                    />
                  </span>
                </div>
                <div className="stemBar rms">
                  <small>RMS</small>
                  <span>
                    <i
                      style={{
                        width: `${s.rms != null ? Math.max(4, Math.min(100, ((s.rms + 60) / 60) * 100)) : 0}%`,
                      }}
                    />
                  </span>
                </div>
              </div>
              <audio
                controls
                src={urls[i]}
                preload="none"
                onPlay={(e) => {
                  const active = e.currentTarget;
                  document.querySelectorAll("audio").forEach((el) => {
                    if (el !== active) el.pause();
                  });
                }}
              />
            </section>
          ))}
          <h3>Vùng cần nghe lại</h3>
          {data.overlaps.map((o, i) => (
            <div className="overlapCard" key={i}>
              <p>
                {o.band} · {o.first} {o.first_share.toFixed(1)}% và {o.second}{" "}
                {o.second_share.toFixed(1)}%
              </p>
              <div className="overlapShareBar" aria-hidden="true">
                <span
                  className="shareFirst"
                  style={{ width: `${Math.min(100, o.first_share)}%` }}
                />
                <span
                  className="shareSecond"
                  style={{ width: `${Math.min(100, o.second_share)}%` }}
                />
              </div>
            </div>
          ))}
          {data.windows.map((w, i) => (
            <p key={i}>
              {w.first} / {w.second} · {w.start}–{w.end} s · {w.band}
            </p>
          ))}
          <p>
            Chia sẻ năng lượng trong cùng dải chưa đủ kết luận che lấp. Nghe lần
            lượt hai bè ở cùng mốc, rồi thử tắt một bè trong bản phối.
          </p>
        </>
      )}
    </>
  );
}
