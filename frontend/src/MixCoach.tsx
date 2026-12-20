import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import type { Advice, Analysis, CoachClip } from "./models";
import "./mix.css";

export function MixCoach({
  file,
  data,
  stop,
  ear = false,
}: {
  file?: File;
  data?: Analysis;
  stop?: () => void;
  ear?: boolean;
}) {
  const [question, ask] = useState(
    ear ? "Cách nghe EQ trong bài này?" : "Sao gộp mono lại mất tiếng?",
  );
  const [genre, style] = useState("");
  const [answer, show] = useState<Advice>();
  const [status, say] = useState("");
  const [busy, wait] = useState(false);
  const [local, enable] = useState(false);
  const [version, choose] = useState<File>();
  const [expanded, expand] = useState(false);
  const [aligned, confirm] = useState(false);
  const bInput = useRef<HTMLInputElement>(null);
  const pending = useRef<AbortController | null>(null);
  const player = useRef<HTMLAudioElement | null>(null);
  function silence() {
    if (player.current) {
      player.current.pause();
      player.current.removeAttribute("src");
      player.current = null;
    }
  }
  function removeB() {
    reset();
    if (bInput.current) bInput.current.value = "";
    choose(undefined);
    confirm(false);
  }
  function reset() {
    pending.current?.abort();
    pending.current = null;
    silence();
    wait(false);
    say("");
    show(undefined);
  }
  useEffect(() => {
    window.addEventListener("stopcoach", silence);
    return () => {
      window.removeEventListener("stopcoach", silence);
      pending.current?.abort();
      silence();
    };
  }, []);
  function listen(c: CoachClip) {
    silence();
    stop?.();
    const audio = new Audio("data:audio/wav;base64," + c.wav);
    player.current = audio;
    audio.onended = () => say("Đã nghe hết mốc");
    void audio
      .play()
      .then(() => {
        if (player.current === audio) say("Đang nghe " + c.name);
      })
      .catch(() => {
        if (player.current === audio) say("Không phát được. Hãy bấm nghe lại.");
      });
  }
  async function submit(b?: File) {
    if (busy) return;
    reset();
    const abort = new AbortController();
    pending.current = abort;
    wait(true);
    say(
      (file ? "Đang đo trên máy · " : "") +
        "Đang tìm nguồn" +
        (local ? " · Chờ mô hình cục bộ" : ""),
    );
    const timer = setTimeout(() => {
      if (pending.current !== abort) return;
      abort.abort();
      wait(false);
      say("Quá thời gian. Thử lại ở chế độ ngoại tuyến.");
    }, 115000);
    try {
      const body = JSON.stringify({
        question,
        genre,
        aligned: !!b && aligned,
        local,
        context: ear ? "ear" : "studio",
      });
      let a = file;
      if (file) {
        const check = await fetch("/api/v1/coach-input", {
          method: "POST",
          signal: abort.signal,
          headers: { "x-classroom": "1", "content-type": "application/json" },
          body,
        });
        if (!check.ok) throw Error();
        if ((await check.json()) !== true) {
          if (b) {
            say("Hãy nêu phép đo cần đối chiếu, ví dụ mono hoặc đỉnh mẫu.");
            return;
          }
          a = undefined;
        }
      }
      const params = new URLSearchParams({ size: String(a?.size || 0) });
      if (data) {
        params.set("start", String(data.start));
        params.set("duration", String(data.duration));
      }
      const response = await fetch("/api/v1/mix-coach?" + params, {
        method: "POST",
        signal: abort.signal,
        headers: {
          "x-classroom": "1",
          "x-question": encodeURIComponent(body),
        },
        body: new Blob([...(a ? [a] : []), ...(b ? [b] : [])]),
      });
      if (!response.ok) throw Error();
      const result: Advice = await response.json();
      if (
        typeof result?.summary !== "string" ||
        !Array.isArray(result.sources) ||
        !Array.isArray(result.observations) ||
        !Array.isArray(result.clips) ||
        result.sources.some((s) => !s.url.startsWith("https://"))
      )
        throw Error();
      if (!abort.signal.aborted) {
        show(result);
        say("");
      }
    } catch {
      if (!abort.signal.aborted)
        say(
          "Chưa nhận được phản hồi. Kiểm tra kết nối cục bộ, tệp và đoạn đo rồi thử lại.",
        );
    } finally {
      clearTimeout(timer);
      if (pending.current === abort) wait(false);
    }
  }
  return (
    <section className="mixCoach" aria-label="Trợ lý học nhạc">
      <small>{ear ? "BÀI NGHE · EQ" : "STUDIO  /  COACH 3.0"}</small>
      <h2>{ear ? "Hỏi về bài này" : "AI Coach · Phân tích bài của tôi"}</h2>
      {!ear && (
        <p>
          {file
            ? data
              ? "Đoạn đã chọn từ " +
                data.start.toFixed(3) +
                " s · " +
                data.duration.toFixed(3) +
                " s"
              : "Bản A · Toàn tệp"
            : "Hỏi kiến thức ngay hoặc chọn âm thanh A ở trên để đo."}
        </p>
      )}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void submit();
        }}
      >
        <label>
          Câu hỏi cho Coach
          <input
            required
            maxLength={500}
            value={question}
            onChange={(e) => {
              reset();
              ask(e.target.value);
            }}
          />
        </label>
        <div className="tools">
          {!ear && (
            <label>
              Thể loại (tùy chọn)
              <input
                maxLength={60}
                value={genre}
                onChange={(e) => {
                  reset();
                  style(e.target.value);
                }}
                placeholder="Ví dụ · Trap"
              />
            </label>
          )}
          {!ear && (
            <label>
              <input
                type="checkbox"
                checked={local}
                onChange={(e) => {
                  reset();
                  enable(e.target.checked);
                }}
              />{" "}
              <span>Dùng Ollama trên máy</span>
            </label>
          )}
          {busy ? (
            <button type="button" onClick={reset}>
              Hủy
            </button>
          ) : (
            <button className="cta" type="submit">
              Hỏi Coach
            </button>
          )}
        </div>
      </form>
      <span aria-live="polite">{status}</span>
      {answer && (
        <article>
          <small>
            {answer.mode} {answer.model_id}
          </small>
          <h3>{answer.summary}</h3>
          <p>{answer.next_action}</p>
          {(answer.listen_window ?? []).length > 0 && (
            <b>
              Nghe tại mốc ·{" "}
              {(answer.listen_window ?? []).map((n) => n.toFixed(3)).join("–")}{" "}
              s
            </b>
          )}
          {!!(answer.clips ?? []).length && (
            <div className="tools">
              {(answer.clips ?? []).map((c) => (
                <button key={c.name} onClick={() => listen(c)}>
                  {c.name}
                </button>
              ))}
              <button
                onClick={() => {
                  silence();
                  say("Đã dừng");
                }}
              >
                Dừng nghe
              </button>
            </div>
          )}
          {!!(answer.observations ?? []).length && (
            <details open>
              <summary>Vì sao? · Số đo trên tệp</summary>
              {(answer.observations ?? []).map((o) => {
                const base = o.id.startsWith("B.")
                  ? (answer.observations ?? []).find(
                      (a) => a.id === "A." + o.id.slice(2),
                    )
                  : undefined;
                return (
                  <p key={o.id}>
                    {o.metric} ·{" "}
                    <b>
                      {o.value == null
                        ? "Không xác định"
                        : Number(o.value.toFixed(5)) + " " + o.unit}
                    </b>{" "}
                    {base?.value != null && o.value != null
                      ? " Δ " +
                        (o.value - base.value).toFixed(5) +
                        " " +
                        (o.unit === "%" ? "điểm %" : o.unit)
                      : ""}{" "}
                    · {o.start.toFixed(3)}–{o.end.toFixed(3)} s
                  </p>
                );
              })}
            </details>
          )}
          <p>{answer.verify}</p>
          {(answer.missing_inputs ?? [])
            .filter((m) => m !== answer.next_action)
            .map((m) => (
              <p key={m}>{m}</p>
            ))}
          <details open>
            <summary>Nguồn và giới hạn</summary>
            {(answer.limitations ?? []).map((l) => (
              <p key={l}>{l}</p>
            ))}
            {(answer.sources ?? []).map((s) => (
              <p key={s.id}>
                <a href={s.url} target="_blank" rel="noreferrer">
                  {s.author} · {s.title} · {s.section}
                </a>
                <br />
                {s.note !== answer.next_action && s.note}
              </p>
            ))}
          </details>
          {answer.lesson_id && (
            <Link to={"/learn/" + answer.lesson_id}>Mở bài liên quan →</Link>
          )}
        </article>
      )}
      {file && (
        <details
          onToggle={(e) => {
            expand(e.currentTarget.open);
            if (!e.currentTarget.open) removeB();
          }}
        >
          <summary>Đo lại bản B</summary>
          <p>
            Xuất cùng vùng Playlist và cùng tempo, giữ khoảng lặng đầu. Chỉ thay
            một yếu tố.
          </p>
          {expanded && (
            <label>
              Chọn bản B
              <input
                ref={bInput}
                type="file"
                accept=".wav,.flac,.mp3"
                onChange={(e) => {
                  reset();
                  choose(e.target.files?.[0]);
                  confirm(false);
                }}
              />
            </label>
          )}
          <label>
            <input
              type="checkbox"
              checked={aligned}
              onChange={(e) => {
                reset();
                confirm(e.target.checked);
              }}
            />{" "}
            Tôi đã căn cùng mốc
          </label>
          {version && (
            <button type="button" onClick={removeB}>
              Bỏ B · {version.name.slice(0, 32)}
            </button>
          )}
          <button
            disabled={busy || !expanded || !version || !aligned}
            onClick={() => submit(version)}
          >
            Đối chiếu tại mốc A
          </button>
        </details>
      )}
    </section>
  );
}
