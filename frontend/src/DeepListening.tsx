import { useState, useEffect } from "react";
import { Link } from "react-router-dom";
import { usePages } from "./ProductionBook";
import type { Notebook, DeepResponse } from "./models";
import { request } from "./http";
import { Keyboard, keys, names } from "./FoundationSound";
import { usePlayer } from "./audio";

const base = {
  guide: true,
  flat: false,
  keyboard: [] as number[],
  variant: 0,
  attempts: [] as number[],
  reason: "",
  choice: "A",
  checked: false,
};
export function DeepListening({
  book,
  topic,
}: {
  book: Notebook;
  topic: number;
}) {
  const s = usePages(book, "theory-" + topic, base);
  const { data: d, change } = s;
  const played = d.keyboard ?? [];
  const [task, show] = useState<DeepResponse>();
  const [error, fail] = useState(false);
  const player = usePlayer();
  useEffect(() => {
    if (!s.loaded) return;
    let live = true;
    const { variant, guide, flat, attempts, checked } = d;
    request<DeepResponse>("production/explore", "POST", {
      topic,
      variant,
      guide,
      flat,
      attempts: checked ? attempts : [],
      keyboard: checked ? (d.keyboard ?? []) : [],
    })
      .then((x) => {
        if (live) {
          fail(false);
          show(x);
        }
      })
      .catch(() => {
        if (live) fail(true);
      });
    return () => {
      live = false;
    };
  }, [
    s.loaded,
    d.variant,
    d.guide,
    d.flat,
    d.checked,
    d.attempts,
    d.keyboard,
    topic,
  ]);
  useEffect(() => {
    const stop = (e: KeyboardEvent) => {
      if (e.key === "Escape") player.stop();
    };
    window.addEventListener("keydown", stop);
    return () => window.removeEventListener("keydown", stop);
  });
  if ((s.error && !s.loaded) || error)
    return <p role="alert">Chưa mở được bài. Hãy tải lại.</p>;
  if (!task) return <p>Đang đọc sổ…</p>;
  function start(variant: number, guide: boolean, flat: boolean) {
    player.stop();
    show(undefined);
    change({ ...base, guide, variant, flat });
  }
  return (
    <fieldset disabled={s.busy}>
      <p>{task.context}</p>
      <div className="fd-row">
        <label>
          Điểm đầu
          <select
            value={d.variant}
            onChange={(e) => start(+e.target.value, d.guide, d.flat)}
          >
            {["Đô", "Sol", "Rê", "Fa", "La", "Mi"].map((x, i) => (
              <option value={i} key={x}>
                {x}
              </option>
            ))}
          </select>
        </label>
        {topic === 2 && (
          <button
            aria-pressed={d.flat}
            onClick={() => start(d.variant, d.guide, !d.flat)}
          >
            Đi về phía giáng
          </button>
        )}
        <button onClick={() => start((d.variant + 1) % 6, false, d.flat)}>
          Tắt gợi ý · đề mới
        </button>
        {!d.guide && (
          <button onClick={() => start(0, true, false)}>Trở về mẫu</button>
        )}
      </div>
      <p>{task.challenge}</p>
      <div className="fd-row">
        {task.examples.map((x) => (
          <button
            key={x.label}
            aria-pressed={player.playing === x.label}
            onClick={() =>
              player.play(
                { ...x, bpm: x.bpm ?? 96, unit: 4, ppq: 480, targetRms: 0.045 },
                x.label,
                false,
              )
            }
          >
            Nghe nháp {x.label}
          </button>
        ))}
        <button onClick={player.stop}>Dừng</button>
      </div>
      {player.deviceError && <p role="alert">{player.deviceError}</p>}
      <div className="fd-answers">
        {task.prompts.map((q, i) => (
          <label key={q}>
            {q}
            <select
              value={d.attempts[i] ?? -1}
              onChange={(e) =>
                change({
                  checked: false,
                  attempts: task.prompts.map((_, j) =>
                    j === i ? +e.target.value : (d.attempts[j] ?? -1),
                  ),
                })
              }
            >
              <option value={-1}>Chọn</option>
              {task.options[i].map((x, n) => (
                <option key={x} value={n}>
                  {x}
                </option>
              ))}
            </select>
          </label>
        ))}
      </div>
      {topic === 2 && (
        <details>
          <summary>Dựng giọng đến bằng tám phím</summary>
          <p>
            Chọn chủ âm trong quãng tám đầu. Đi lên tới lần lặp của chủ âm. Bàn
            phím hiển thị tên thông dụng, hóa biểu kiểm riêng.
          </p>
          <Keyboard
            notes={played}
            press={(pitch) => {
              player.play(keys([pitch]), "Phím", false);
              if (played.length < 8)
                change({ keyboard: [...played, pitch], checked: false });
            }}
          />
          <output>{played.map((n) => names[n % 12]).join(" · ")}</output>
          <div className="fd-row">
            <button
              disabled={!played.length}
              onClick={() =>
                change({ keyboard: played.slice(0, -1), checked: false })
              }
            >
              Lùi một phím
            </button>
            <button
              disabled={!played.length}
              onClick={() => player.play(keys(played), "Thang âm", false)}
            >
              Nghe phím đã dựng
            </button>
          </div>
        </details>
      )}
      <button
        disabled={task.prompts.some((_, i) => (d.attempts[i] ?? -1) < 0)}
        onClick={() => change({ checked: true })}
      >
        Đối chiếu lựa chọn
      </button>
      {(d.guide || d.checked) && (
        <>
          <p role="status" data-passed={task.correct}>
            {task.feedback.join(" • ")}
          </p>
          <p>{task.tip}</p>
        </>
      )}
      <div className="fd-row">
        <label>
          Muốn giữ
          <select
            value={d.choice}
            onChange={(e) => change({ choice: e.target.value })}
          >
            {task.examples.map((x) => (
              <option key={x.label}>{x.label}</option>
            ))}
          </select>
        </label>
        <label>
          Lý do nghe được
          <input
            maxLength={360}
            value={d.reason}
            onChange={(e) => change({ reason: e.target.value })}
          />
        </label>
        <button onClick={() => s.save()}>Lưu hai nháp và quyết định</button>
      </div>
      <small>
        Tự giải thích · không cộng điểm nghe. Đã lưu {s.rows.length} lượt.
      </small>
      {s.error && <p role="alert">{s.error}</p>}
      {s.rows.length > 0 && (
        <details>
          <summary>Nghe lại quyết định đã lưu</summary>
          {s.rows.map((r) => {
            const a = JSON.parse(r.payload) as typeof base;
            return (
              <button
                key={r.revision}
                onClick={() => {
                  player.stop();
                  change(a);
                }}
              >
                Lượt {r.revision} · {a.choice} · {a.reason}
              </button>
            );
          })}
        </details>
      )}
      {topic === 2 && (
        <p>
          <Link
            to="/learn/foundation/production"
            state={{ foundationBook: book, circleDrafts: task.examples }}
          >
            Thử hai cách kết trong Sản xuất
          </Link>
        </p>
      )}
      <Link to="/learn/foundation/piece" state={{ foundationBook: book }}>
        Dùng trong bài của tôi
      </Link>
    </fieldset>
  );
}
