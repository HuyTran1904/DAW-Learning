import { useState, useEffect } from "react";
import { Link, useSearchParams } from "react-router-dom";
import type { PathLesson, Notebook } from "./models";
import { request } from "./http";
import { usePlayer } from "./audio";
import { Keyboard, keys, names } from "./FoundationSound";
import {DeepListening} from "./DeepListening";
export function FoundationPath({ book }: { book: Notebook }) {
  const [list, fill] = useState<PathLesson[]>([]),
    [error, warn] = useState(false);
  const [params, set] = useSearchParams();
  const index = Number(params.get("step")) || 0;
  const lesson = list[index] ?? list[0];
  const deep=params.get("deep")==="1"
  const [answer, respond] = useState(-1),
    [tones, mark] = useState<number[]>([]);
  const p = usePlayer(() => {});
  useEffect(() => {
    request<PathLesson[]>("foundation/path")
      .then(fill)
      .catch(() => warn(true));
  }, []);
  useEffect(() => {
    function stop(e: KeyboardEvent) {
      if (e.key === "Escape") p.stop();
    }
    window.addEventListener("keydown", stop);
    return () => window.removeEventListener("keydown", stop);
  });
  if (!lesson)
    return (
      <p role="status">
        {error ? "Không mở được bài. Hãy thử tải lại." : "Đang mở bài…"}
      </p>
    );
  function jump(i: number) {
    p.stop();
    respond(-1);
    mark([]);
    set({ step: String(i) });
  }
  return (
    <>
      <section>
        <div className="fd-row">
          {list.slice(0, 6).map((x, i) => (
            <button
              key={x.title}
              aria-pressed={x === lesson}
              onClick={() => jump(i)}
            >
              {i + 1} · {x.title}
            </button>
          ))}
        </div>
        <h2>{lesson.title}</h2>
        {(index<6||index===9)&& <button aria-pressed={deep} onClick={()=>{p.stop();set({step:String(index),deep:deep?"0":"1"})}}>{deep?"Về phần ngắn":"Học sâu hơn"}</button>}
        {deep && (index<6||index===9) ? <DeepListening key={JSON.stringify([book,index])} book={book} topic={index===9?2:index}/> : <>
        <div className="fd-row">
          {lesson.examples.map((x) => (
            <button
              key={x.label}
              aria-pressed={p.playing === x.label}
              onClick={() => {
                mark(
                  x.notes
                    .filter((n) => n.track === "Piano")
                    .map((n) => n.pitch),
                );
                p.play(
                  { ...x, ppq: 480, unit: 4, bpm: x.bpm ?? 96 },
                  x.label,
                  false,
                );
              }}
            >
              {x.label}
            </button>
          ))}
          <button onClick={p.stop}>Dừng</button>
        </div>
        <p>{lesson.listen}</p>
        {index === 0 || index === 11 ? (
          <div className="fd-grid">
            {(index === 0
              ? Array.from({ length: 8 }, (_, i) => i)
              : [0, 1, 2, 3, 4, 5]
            ).map((i) => (
              <button
                key={i}
                aria-pressed={tones.includes(i)}
                onClick={() =>
                  mark(
                    tones.includes(i)
                      ? tones.filter((n) => n !== i)
                      : [...tones, i],
                  )
                }
              >
                {i + 1}
              </button>
            ))}
            <button
              disabled={!tones.length}
              onClick={() =>
                p.play(
                  {
                    ...keys([]),
                    beats: 4,
                    notes: tones.map((i) => ({
                      ...keys([60]).notes[0],
                      tick: i * (index === 0 ? 240 : 320),
                      length: 150,
                    })),
                  },
                  "Gõ",
                  false,
                )
              }
            >
              Nghe lưới
            </button>
          </div>
        ) : (
          <>
            <Keyboard
              base={48}
              count={36}
              notes={tones}
              press={(n) => {
                mark([n]);
                p.play(keys([n]), String(n), false);
              }}
            />
            <output>
              {tones.map((n) => names[n % 12] + " " + n).join(" · ")}
            </output>
          </>
        )}
        {p.deviceError && (
          <p role="alert">{p.deviceError} Chưa kiểm phần nghe.</p>
        )}
        <h3>{lesson.question}</h3>
        <div className="fd-row">
          {lesson.choices.map((c, i) => (
            <button
              key={c}
              aria-pressed={answer === i}
              onClick={() => respond(i)}
            >
              {c}
            </button>
          ))}
        </div>
        {answer >= 0 && (
          <p role="status" data-passed={answer === lesson.correct}>
            {answer === lesson.correct ? "Đúng. " : "Thử lại. "}
            {lesson.reason}
          </p>
        )}
        </>}
      </section>
      <aside>
        <h2>Dùng trong bài của tôi</h2>
        <p>{lesson.project}</p>
        <Link
          state={{ resumeStudy: true, book }}
          to={"/learn/self/" + lesson.unit}
        >
          Bài gốc · {lesson.unit}
        </Link>
        {index === 0 && (
          <Link to="/learn/foundation/sound?unit=F01.03">So 3/4 và 6/8</Link>
        )}
        {index === 3 && (
          <Link to="/learn/foundation/degree">Chọn hợp âm trong giọng</Link>
        )}
        <Link to={"/learn/foundation/practice?skill=" + lesson.skill}>
          Tự làm và ôn
        </Link>
        <Link to="/learn/foundation/piece">Về bản 16 ô</Link>
        <button onClick={() => jump((index + 1) % list.length)}>
          Tiếp · {list[(index + 1) % list.length].title}
        </button>
        <details>
          <summary>Mở rộng sau sáu chặng</summary>
          <div className="fd-row">
            {list.slice(6).map((x, i) => (
              <button
                key={x.title}
                aria-pressed={x === lesson}
                onClick={() => jump(i + 6)}
              >
                {x.title}
              </button>
            ))}
          </div>
        </details>
        <small>Câu hỏi ở đây để tự kiểm. Vào Tự luyện để lưu bằng chứng.</small>
      </aside>
    </>
  );
}
