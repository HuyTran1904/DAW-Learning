import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { usePlayer, type Playback } from "./audio";
import type { FoundationTopic } from "./models";
import { request } from "./http";

export const names = [
  "Đô",
  "Đô♯",
  "Rê",
  "Mi♭",
  "Mi",
  "Fa",
  "Fa♯",
  "Sol",
  "Sol♯",
  "La",
  "Si♭",
  "Si",
];
export function keys(pitches: number[], block = false): Playback {
  return {
    bpm: 88,
    unit: 4,
    ppq: 480,
    beats: block ? 2 : pitches.length,
    notes: pitches.map((pitch, i) => ({
      pitch,
      tick: block ? 0 : i * 480,
      length: block ? 880 : 400,
      velocity: 65,
      track: "Piano",
    })),
  };
}
export function Keyboard({
  notes,
  press,
  base = 60,
  count = 24,
}: {
  notes: number[];
  press: (n: number) => void;
  base?: number;
  count?: number;
}) {
  let white = 0;
  return (
    <div className="fd-keys" aria-label="Phím đàn">
      {Array.from({ length: count }, (_, i) => {
        const n = base + i,
          black = [1, 3, 6, 8, 10].includes(n % 12);
        const start = white * 2 + (black ? 0 : 1);
        if (!black) white++;
        return (
          <button
            key={n}
            className={black ? "fd-black" : ""}
            style={{ gridColumn: start + " / span 2" }}
            aria-label={names[n % 12] + " MIDI " + n}
            aria-pressed={notes.includes(n)}
            onPointerDown={(e) => {
              if (!e.button) press(n);
            }}
            onClick={(e) => {
              if (e.detail === 0) press(n);
            }}
          >
            {black ? names[n % 12].at(-1) : names[n % 12]}
          </button>
        );
      })}
    </div>
  );
}
const roman = ["I", "ii", "iii", "IV", "V", "vi", "vii°"];
const pitches = [60, 62, 64, 65, 67, 69, 71, 72, 74, 76, 77];
function triad(i: number) {
  return [pitches[i], pitches[i + 2], pitches[i + 4]];
}
function label(chord: number[]) {
  return chord.map((n) => names[n % 12]).join("–");
}
export function Degree({ book }: { book: import("./models").Notebook }) {
  const [degree, choose] = useState(1),
    [tried, mark] = useState(false),
    [middle, set] = useState(66);
  const p = usePlayer(() => {});
  const chord = triad(degree);
  return (
    <>
      <section>
        <small>F03.02 · Trước khi nối hai hợp âm</small>
        <h2>
          Mình đã dựng được một hợp âm rồi, làm sao biết có thể chọn hợp âm nào
          tiếp theo trong giọng này?
        </h2>
        <p>
          Đô trưởng · Chọn bậc đầu. Bỏ qua một phím trắng, lấy phím tiếp theo.
          Làm thêm một lần.
        </p>
        <div className="fd-row">
          {roman.map((v, i) => (
            <button
              key={v}
              aria-pressed={degree === i}
              onClick={() => {
                p.stop();
                choose(i);
              }}
            >
              {v} · {names[pitches[i] % 12]}
            </button>
          ))}
        </div>
        <Keyboard
          notes={chord}
          press={(n) => p.play(keys([n]), String(n), false)}
        />
        <div className="fd-row">
          <button onClick={() => p.play(keys(chord), "Tách", false)}>
            Nghe từng nốt
          </button>
          <button
            className="fd-primary"
            onClick={() =>
              p.play(keys(chord, true), "Khối", false, undefined, false, () =>
                mark(true),
              )
            }
          >
            Nghe hợp âm
          </button>
          <button onClick={p.stop}>Dừng</button>
          <strong>{label(chord)}</strong>
        </div>
        <p>
          {
            [
              "trưởng · 4 rồi 3",
              "thứ · 3 rồi 4",
              "thứ · 3 rồi 4",
              "trưởng · 4 rồi 3",
              "trưởng · 4 rồi 3",
              "thứ · 3 rồi 4",
              "giảm · 3 rồi 3",
            ][degree]
          }{" "}
          bán âm. So I, ii và vii°. Chữ thường chỉ hợp âm thứ, dấu ° chỉ hợp âm
          giảm ở đây.
        </p>
        {tried && (
          <details>
            <summary>Bảng bảy bậc</summary>
            <div className="fd-row">
              {roman.map((r, i) => (
                <button key={r} onClick={() => choose(i)}>
                  {r} · {label(triad(i))}
                </button>
              ))}
            </div>
          </details>
        )}
        {p.deviceError && (
          <p role="alert">{p.deviceError} Chưa kiểm phần nghe.</p>
        )}
      </section>
      <aside>
        <h2>Sửa bậc ii</h2>
        <p>
          Rê–Fa♯–La có Fa♯ cao hơn Fa một bán âm. Nghe hai cách, rồi sửa nốt
          giữa để ở trong Đô trưởng.
        </p>
        <div className="fd-row">
          {[66, 65].map((n) => (
            <button
              key={n}
              onClick={() =>
                p.play(keys([62, n, 69], true), names[n % 12], false)
              }
            >
              Nghe {names[n % 12]}
            </button>
          ))}
        </div>
        <label>
          Nốt giữa
          <select value={middle} onChange={(e) => set(+e.target.value)}>
            {[64, 65, 66, 67].map((n) => (
              <option key={n} value={n}>
                {names[n % 12]}
              </option>
            ))}
          </select>
        </label>
        <p role="status">
          {middle === 65
            ? "Đúng · Rê tới Fa là 3 bán âm, Fa tới La là 4. Đây là Rê thứ. Có thể cố ý dùng Fa♯ để dẫn lên Sol."
            : "Đếm ba bán âm lên từ Rê, rồi kiểm lại bốn bán âm tới La."}
        </p>
        <Link state={{ resumeStudy: true, book }} to="/learn/self/F03.02">
          Thử đảo bè, giữ tên hợp âm
        </Link>
        <p>
          <Link to="/learn/foundation/practice?skill=chord">
            Tắt gợi ý · tự dựng ii trong Sol trưởng
          </Link>
        </p>
      </aside>
    </>
  );
}
export function Topics({ book }: { book: import("./models").Notebook }) {
  const [items, show] = useState<FoundationTopic[]>([]),
    [problem, error] = useState(false);
  const [params, set] = useSearchParams();
  const p = usePlayer(() => {});
  const [notes, select] = useState<number[]>([]);
  useEffect(() => {
    request<FoundationTopic[]>("foundation/topics")
      .then(show)
      .catch(() => error(true));
  }, []);
  const t = items.find((x) => x.unit_id === params.get("unit")) ?? items[0];
  if (!t)
    return (
      <p role="status">
        {problem ? "Chưa đọc được bài. Tải lại để thử lại." : "Đang mở bài…"}
      </p>
    );
  return (
    <>
      <section>
        <div className="fd-row">
          {items.map((x) => (
            <button
              key={x.unit_id}
              aria-pressed={x === t}
              onClick={() => {
                p.stop();
                select([]);
                set({ unit: x.unit_id });
              }}
            >
              {x.title}
            </button>
          ))}
        </div>
        <h2>{t.title}</h2>
        <p>{t.listen}</p>
        <div className="fd-row">
          {t.examples.map((x) => (
            <button
              key={x.label}
              aria-pressed={p.playing === x.label}
              onClick={() => {
                select(
                  x.notes
                    .filter((n) => n.track === "Piano" || n.track === "Bass")
                    .map((n) => n.pitch),
                );
                p.play(
                  { ...x, unit: 4, bpm: x.bpm ?? 96, ppq: x.ppq ?? 480 },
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
        <Keyboard
          base={55}
          count={24}
          notes={notes}
          press={(n) => {
            select([n]);
            p.play(keys([n]), String(n), false);
          }}
        />
        <output>
          {notes.map((n) => names[n % 12] + " " + n).join("  ") ||
            "Bấm phím để nghe thử · Số MIDI"}
        </output>
        {p.deviceError && <p role="alert">{p.deviceError}</p>}
      </section>
      <aside>
        <h2>Tự thử trên dự án</h2>
        <p>{t.action}</p>
        <Link
          state={{ resumeStudy: true, book }}
          to={"/learn/self/" + t.unit_id}
        >
          Mở bài và ghi kết quả · {t.unit_id}
        </Link>
      </aside>
    </>
  );
}
