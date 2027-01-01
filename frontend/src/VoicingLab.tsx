import { useState, useEffect, useRef } from "react";
import { Link, useSearchParams } from "react-router-dom";
import type { LabChord, Note, Notebook, PracticeClip } from "./models";
import { request } from "./http";
import { Keyboard, keys, names } from "./FoundationSound";
import { type BookSession, SwitchBook } from "./FoundationBook";
import { usePlayer } from "./audio";

export function SendClip({
  book,
  layer,
  origin,
  notes,
}: {
  book: Notebook;
  origin?: Partial<PracticeClip>;
  layer: PracticeClip["layer"];
  notes: Note[];
}) {
  if (!notes.length) return null;
  if (notes.some((n) => n.tick + n.length > 1920))
    return <p>Đoạn dài hơn một ô. Giữ nháp nguồn và chọn đoạn ngắn hơn.</p>;
  return (
    <Link
      to="/learn/foundation/piece"
      state={{
        foundationBook: book,
        transfer: { book, clip: { ...origin, notes, layer, version: 1 } },
      }}
    >
      Chọn ô nhận trong bản 16 ô
    </Link>
  );
}
const letters = "C C♯ D E♭ E F F♯ G G♯ A B♭ B".split(" ");
const label = (n: number) => names[n % 12] + " " + letters[n % 12];
const initial = { tonic: 0, mode: 0, degree: 2, quality: 0, inversion: 0 };
type Settings = typeof initial;
export function VoicingLab({ book, open }: BookSession) {
  const [params] = useSearchParams();
  const unit = params.get("unit") || "F03.02";
  const storage = JSON.stringify(["phim", book.profile, book.project, unit]);
  const [history, save] = useState<Settings[]>(() => {
    try {
      return [JSON.parse(sessionStorage.getItem(storage) ?? "null") ?? initial];
    } catch {
      return [initial];
    }
  });
  const [future, remember] = useState<Settings[]>([]);
  const [a, keep] = useState<number[]>([]);
  const [data, show] = useState<LabChord>();
  const cache = useRef(new Map<Settings, LabChord>());
  const [failed, warn] = useState(false);
  const v = history.at(-1)!;
  const p = usePlayer(() => {});
  useEffect(() => {
    let active = true;
    try {
      sessionStorage.setItem(storage, JSON.stringify(v));
    } catch {
      /* memory only */
    }
    if (cache.current.has(v)) return;
    request<LabChord>(
      "foundation/voicing?" +
        new URLSearchParams(Object.entries(v).map(([k, n]) => [k, String(n)])),
    )
      .then((r) => {
        if (active) {
          cache.current.set(v, r);
          show(r);
        }
      })
      .catch(() => {
        if (active) warn(true);
      });
    return () => {
      active = false;
    };
  }, [v, storage]);
  function change(next: Settings[], redo: Settings[]) {
    p.stop();
    show(cache.current.get(next.at(-1)!));
    save(next);
    remember(redo);
  }
  function hear(n: number) {
    p.play(keys([n]), String(n), false);
  }
  const notes = data?.pitches ?? [];
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if (e.key === "Escape") p.stop();
      if (
        e.repeat ||
        e.altKey ||
        e.ctrlKey ||
        e.metaKey ||
        (e.target as HTMLElement).closest("input,select,textarea,dialog")
      )
        return;
      const i = "awsedftgyhujk".indexOf(e.key.toLowerCase());
      if (i >= 0) hear(60 + i);
      if (e.key === "1" && a.length) p.play(keys(a, true), "A", false);
      if (e.key === "2" && notes.length) p.play(keys(notes, true), "B", false);
    }
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  });
  if (failed)
    return <p role="alert">Không mở được phòng phím. Tải lại để thử.</p>;
  if (!data) return <p role="status">Đang đặt phím…</p>;
  const field = (
    key: keyof Settings,
    title: string,
    opts: string[],
    start = 0,
  ) => (
    <label>
      {title}
      <select
        value={v[key]}
        onChange={(e) => {
          const next = { ...v, [key]: +e.target.value };
          if (next.quality < 7) next.inversion = Math.min(next.inversion, 2);
          change([...history.slice(-30), next], []);
        }}
      >
        {opts.map((x, i) => (
          <option key={i} value={i + start}>
            {x}
          </option>
        ))}
      </select>
    </label>
  );
  return (
    <>
      <section>
        <div className="fd-row">
          <button onClick={() => p.play(keys(notes), "Tách", false)}>
            Từng nốt
          </button>
          <button
            className="fd-primary"
            onClick={() => p.play(keys(notes, true), "B", false)}
          >
            2 · Nghe B
          </button>
          <button onClick={() => hear(notes[0])}>Nghe bass</button>
          <button onClick={p.stop}>Dừng</button>
          <button onClick={() => keep(notes)}>Giữ A</button>
          <button
            disabled={!a.length}
            onClick={() => p.play(keys(a, true), "A", false)}
          >
            1 · Nghe A
          </button>
        </div>
        <div className="fd-answers">
          {field(
            "tonic",
            "Chủ âm",
            names.map((_, i) => label(i)),
          )}
          {field("mode", "Âm giai", data.modes)}
          {field(
            "degree",
            "Bậc",
            data.scale.map((n, i) => i + 1 + " · " + label(n)),
            1,
          )}
          {field("quality", "Cấu tạo", data.qualities)}
          {field(
            "inversion",
            "Thế đảo",
            ["Gốc", "Đảo một", "Đảo hai", "Đảo ba"].slice(
              0,
              v.quality < 7 ? 3 : 4,
            ),
          )}
        </div>
        <div className="fd-roll" aria-label="Piano Roll">
          {notes.map((n) => (
            <button
              key={n}
              onClick={() => hear(n)}
              style={{ bottom: (n - 48) * 3 + "px" }}
              aria-label={label(n) + " MIDI " + n}
            />
          ))}
        </div>
        <Keyboard base={48} count={36} notes={notes} press={hear} />
        <output>
          {notes
            .map((n) =>
              [
                label(n),
                n,
                n % 12 === data.root ? "◆ gốc" : "",
                n === notes[0] ? "▼ bass" : "",
                a.includes(n) ? "● chung" : "",
              ].join(" "),
            )
            .join(" · ")}
        </output>
        {p.deviceError && (
          <p role="alert">{p.deviceError} Chưa kiểm phần nghe.</p>
        )}
      </section>
      <aside>
        <h2>Đổi một yếu tố</h2>
        <div className="fd-row">
          <button
            disabled={history.length < 2}
            onClick={() => change(history.slice(0, -1), [v, ...future])}
          >
            Hoàn tác
          </button>
          <button
            disabled={!future.length}
            onClick={() => change([...history, future[0]], future.slice(1))}
          >
            Làm lại
          </button>
        </div>
        <p>
          Giữ A rồi đổi thế đảo. Nghe đáy, tìm phím đứng yên. Chọn Theo bậc để
          lấy nốt trong âm giai.
        </p>
        <small>
          A W S E D F T G Y H U J K · Đô 60 đến 72. Tên trên phím cố định, có
          thể có tên đồng âm.
        </small>
        <SendClip book={book} layer="voicing" origin={{source_tonic:v.tonic,source_minor:v.mode!==0,source_degree:v.degree}} notes={keys(notes, true).notes} />
        <Link to={"/learn/self/" + unit} state={{ book, resumeStudy: true }}>
          Về bài · {unit}
        </Link>
        <SwitchBook book={book} open={open} />
      </aside>
    </>
  );
}
