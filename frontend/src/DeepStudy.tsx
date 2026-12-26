import { useState } from "react";
import { Link } from "react-router-dom";
import type { DeepLesson, StudyLog } from "./models";

type Props = {
  d: DeepLesson;
  e: StudyLog;
  patch: (v: Partial<StudyLog>) => void;
};
export function task(d: DeepLesson, e: StudyLog, transfer: string) {
  if (e.brief === 1) return d.assignment;
  return e.challenge === "recall"
    ? d.recall
    : e.challenge === "week"
      ? d.week
      : transfer;
}

export function Teaching({
  d,
  e,
  patch,
  reveal,
  stage,
  navigate,
}: {
  reveal: () => void;
  stage?: number;
  navigate: (step: number) => void;
} & Props) {
  const [index, choose] = useState(0);
  const route = e.route || "learn",
    step = e.step || 0;
  const assisted = e.help > 0,
    solo = route === "solo";
  const item = d.steps[step],
    problem = d.problems[index];
  return (
    <section className="teaching">
      <nav aria-label="Cách học">
        {(["learn", "guide", "solo"] as const).map((value, i) => (
          <button
            key={value}
            aria-pressed={value === route}
            onClick={() => {
              patch({ route: value });
              navigate(value === "learn" ? 1 : 3);
            }}
          >
            {["Học từ đầu", "Có hướng dẫn", "Tự làm từ đề"][i]}
          </button>
        ))}
      </nav>
      <h2>{solo ? "Tự làm trên bản riêng" : d.problem}</h2>
      <p>{d.output}</p>
      {solo && (
        <p>
          Chỉ xem đề · mở kiến thức nền không tính gợi ý. Khi cần xem ví dụ
          giải, hãy mở từng mức hỗ trợ.
        </p>
      )}
      <details>
        <summary>Chuẩn bị và kỹ năng nền</summary>
        <p>{d.alternative}</p>
        {d.prerequisites.map((p) => (
          <p key={p.id}>
            {p.kind} · <Link to={"/learn/self/" + p.id}>{p.id}</Link> · {p.why}
          </p>
        ))}
        <small>{d.source}</small>
      </details>
      <details open={stage === 1 || route === "learn"}>
        <summary>Hiểu nguyên lý · đọc tự do</summary>
        <strong>{d.predict}</strong>
        <details>
          <summary>Đối chiếu dự đoán</summary>
          {d.explain}
        </details>
        {d.principles.map((s) => (
          <p key={s}>{s}</p>
        ))}
        <p>
          <b>Khi nào làm khác? </b>
          {d.exception}
        </p>
      </details>
      {!solo && (
        <div className="step91">
          <small>
            THỰC HÀNH · {step + 1} / {d.steps.length}
          </small>
          <div aria-live="polite">
            <p>{item.action}</p>
            <p>
              <strong>Kiểm ngay · </strong>
              {item.check}
            </p>
            <p>
              <strong>Nếu sai · </strong>
              {item.undo}
            </p>
          </div>
          <button disabled={!step} onClick={() => patch({ step: step - 1 })}>
            Lùi một bước
          </button>
          {step + 1 < d.steps.length ? (
            <button className="cta" onClick={() => patch({ step: step + 1 })}>
              Bước tiếp theo
            </button>
          ) : (
            <button
              onClick={() =>
                stage === undefined
                  ? document.getElementById("proof91")?.focus()
                  : navigate(4)
              }
            >
              Ghi bằng chứng
            </button>
          )}
          <p>{d.checkpoint}</p>
          <details>
            <summary>So công bằng và đổi bối cảnh</summary>
            <p>{d.compare}</p>
            {d.vary}
          </details>
        </div>
      )}
      <details>
        <summary>Tự tìm lỗi · chọn dấu hiệu</summary>
        {d.problems.map((v, i) => (
          <button
            key={v.sign}
            aria-pressed={index === i}
            onClick={() => choose(i)}
          >
            {v.sign}
          </button>
        ))}
        <p>{problem.test}</p>
        {!solo ||
        assisted ||
        e.state === "checked" ||
        d.id === "Z01.08" ||
        d.id === "Z01.01" ? (
          <p>{problem.remedy}</p>
        ) : (
          <p>
            Hãy tự chọn cách xử lý. Có thể chuyển sang học từng bước hoặc mở gợi
            ý.
          </p>
        )}
      </details>
      {d.id === "Z01.08" && (
        <label>
          Bạn thấy gì khi phát?
          <select
            value={e.observation || ""}
            onChange={(ev) => patch({ observation: ev.target.value })}
          >
            <option value="">Chọn quan sát</option>
            {d.problems.map((v) => (
              <option key={v.sign}>{v.sign}</option>
            ))}
          </select>
        </label>
      )}
      {e.observation && (
        <p>{d.problems.find((p) => p.sign === e.observation)?.test}</p>
      )}
      {assisted &&
        d.hints.slice(0, e.help).map((s, i) => (
          <p key={s}>
            {i + 1} · {s}
          </p>
        ))}
      {e.help === 3 ? (
        <details>
          <summary>Ví dụ đã giải · tình huống minh họa</summary>
          {d.example}
        </details>
      ) : (
        <>
          <p>Gợi ý được ghi ngay cho lượt này. Ví dụ có lời giải mở ở mức 3.</p>
          <button onClick={reveal}>Gợi ý mức {e.help + 1}</button>
        </>
      )}
      <p>
        Đã dùng {e.help}/3 mức ·{" "}
        {assisted ? "Luyện có trợ giúp" : "Chưa mở gợi ý"}
      </p>
    </section>
  );
}

export function Evidence({ d, e, patch }: Props) {
  const answers = d.evidence.map((prompt, i) => ({
    prompt,
    value: e.answers?.[i]?.value || "",
  }));
  return (
    <div className="notes91">
      {answers.map((a, i) => (
        <label key={a.prompt}>
          {a.prompt}
          <textarea
            rows={2}
            maxLength={600}
            value={a.value}
            onChange={(ev) =>
              patch({
                answers: answers.map((b, j) =>
                  i === j ? { ...b, value: ev.target.value } : b,
                ),
              })
            }
          />
        </label>
      ))}
      <small>{d.limit}</small>
    </div>
  );
}
export function Review91({ d, e, patch }: Props) {
  const focus =
    d.criteria.find((c) => e.ratings[c.axis] === 0) ||
    d.criteria.find((c) => e.ratings[c.axis] === -1);
  return (
    <>
      <details className="rubric91">
        <summary>Đối chiếu {d.criteria.length} tiêu chí riêng</summary>
        {d.criteria.map((c) => {
          const value = e.ratings[c.axis];
          return (
            <div key={c.axis}>
              <label>
                {c.title}
                <select
                  value={value}
                  onChange={(ev) =>
                    patch({
                      ratings: e.ratings.map((v, i) =>
                        i === c.axis ? Number(ev.target.value) : v,
                      ),
                    })
                  }
                >
                  <option value={-1}>Chưa có bằng chứng</option>
                  <option value={-2}>Không áp dụng</option>
                  {c.levels.map((s, i) => (
                    <option key={s} value={i}>
                      {i} · {s}
                    </option>
                  ))}
                </select>
              </label>
              <details>
                <summary>Vì sao? · {c.title}</summary>
                <p>
                  Đề {e.brief} · {e.marker || "Chưa ghi bằng chứng"}
                </p>
                {c.levels.map((s, i) => (
                  <p key={s}>
                    {i === value ? "Bạn chọn " : ""}
                    {i} · {s}
                  </p>
                ))}
                {d.recheck}
              </details>
            </div>
          );
        })}
      </details>
      <div className="step91">
        <b>
          {focus ? "Tự kiểm tiếp · " + focus.title : "Đối chiếu quyết định"}
        </b>
        <p>
          {e.marker ? "Bạn ghi “" + e.marker + "”. " : ""}
          {d.recheck}
        </p>
        <small>{d.limit}</small>
        {e.state === "checked" && <p>{d.onward}</p>}
      </div>
    </>
  );
}
