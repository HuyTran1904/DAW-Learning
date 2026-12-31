import { useEffect, useState, useRef } from "react";
import { Link, useBlocker } from "react-router-dom";
import { request } from "./http";
import type {
  PieceData,
  PieceBar,
  PieceTake,
  Notebook,
  WaveProof,
  WorkLog,
} from "./models";
import { type BookSession, SwitchBook } from "./FoundationBook";
import { emptyPiece, tone, arrangePiece } from "./foundationScore";
import { names } from "./FoundationSound";
import { render, usePlayer } from "./audio";
import { saveBlob } from "./song";
import { wave24 } from "./pcm10";
import { answers, idea } from "./work16";

function wave(d: PieceData) {
  return wave24([render(arrangePiece(d), 44100)], 44100);
}
const support = {
  blank: "Từ trống",
  four: "Nối từ 4 ô",
  eight: "Nối từ 8 ô",
  guided: "Có gợi ý",
};
export function Piece({ book, open }: BookSession) {
  return <Editor key={JSON.stringify(book)} book={book} open={open} />;
}
function Editor({
  book,
  open,
}: {
  book: Notebook;
  open: (b: Notebook) => void;
}) {
  const [rows, setRows] = useState<PieceTake[]>([]),
    [d, set] = useState(emptyPiece),
    [busy, wait] = useState(true);
  const [dirty, changed] = useState(false),
    [error, warn] = useState(""),
    [view, look] = useState(0);
  const [tab, show] = useState("Lưới"),
    [message, say] = useState("");
  const strip = useRef<HTMLDivElement>(null);
  const block = useBlocker(busy || dirty);
  const p = usePlayer((id, pos) => {
    const i = id === "Ô" ? d.cursor : Math.floor(pos * 16);
    const current = strip.current?.querySelector("[data-here]");
    if (current !== strip.current?.children[i]) {
      current?.removeAttribute("data-here");
      strip.current?.children[i]?.setAttribute("data-here", "true");
    }
  });
  const latest = rows.at(-1);
  const before = rows.filter((x) => x.submitted).at(-1) ?? latest;
  const take = rows[view];
  const firstGap = take?.evidence.find((x) => !x.observed);
  const bar = d.bars[d.cursor];
  function accept(all: PieceTake[]) {
    setRows(all);
    look(Math.max(0, all.length - 1));
    set(all.at(-1)?.data ?? emptyPiece());
    changed(false);
  }
  useEffect(() => {
    request<PieceTake[]>("foundation/piece", "POST", book)
      .then(accept)
      .catch(() => warn("Không đọc được sổ. Tải lại trước khi lưu."))
      .finally(() => wait(false));
  }, [book]);
  useEffect(() => {
    if (!dirty && !busy) return;
    function warnExit(e: BeforeUnloadEvent) {
      e.preventDefault();
      e.returnValue = "";
    }
    window.addEventListener("beforeunload", warnExit);
    return () => window.removeEventListener("beforeunload", warnExit);
  }, [dirty, busy]);
  function patch(fields: Partial<PieceData>) {
    const sound =
      fields.bars !== undefined ||
      fields.bpm !== undefined ||
      fields.tonic !== undefined ||
      fields.minor !== undefined;
    if (sound || fields.cursor !== undefined) p.stop();
    if (sound) heard(0);
    set({
      ...d,
      ...fields,
      ...(sound
        ? { wave: null, matches: false, checked: false, compared: false }
        : {}),
    });
    changed(true);
    say("");
  }
  function update(fields: Partial<PieceBar>) {
    patch({
      bars: d.bars.map((b, i) => (i === d.cursor ? { ...b, ...fields } : b)),
    });
  }
  async function save(submitted: boolean) {
    if (busy) return;
    wait(true);
    warn("");
    p.stop();
    try {
      const all = await request<PieceTake[]>("foundation/piece", "PUT", {
        ...book,
        data: d,
        operation: crypto.randomUUID(),
        revision: latest?.revision ?? 0,
        submitted,
      });
      accept(all);
      heard(0);
      say((submitted ? "Đã nộp" : "Đã lưu nháp") + " · bản " + all.length);
      if (submitted) show("Bằng chứng");
    } catch {
      warn(
        "Chưa lưu. Kiểm tra kết nối và phiên bản mới ở tab khác. Bài đang sửa vẫn còn ở đây.",
      );
    } finally {
      wait(false);
    }
  }
  async function useBeat() {
    wait(true);
    warn("");
    try {
      const r = await request<WorkLog>("projects16/read", "POST", {
        ...book,
        kind: "beat",
      });
      const saved = r.versions.at(-1)?.data;
      if (!saved) throw Error();
      const pads = answers(saved).beatChoice === "A" ? idea().pads : saved.pads;
      patch({
        support: "four",
        bars: d.bars.map((b, i) =>
          i < 4
            ? {
                ...b,
                kick: 5,
                clap:
                  i === 3
                    ? pads.reduce<number>((a, x, j) => a + (x << j), 0)
                    : 10,
              }
            : b,
        ),
      });
    } catch {
      warn(
        "Chưa có Bốn ô nhịp trong sổ này. Mở đúng hồ sơ và tên dự án đã lưu.",
      );
    } finally {
      wait(false);
    }
  }
  async function verify(file: File) {
    wait(true);
    warn("");
    try {
      if (file.size > 32 * 1024 * 1024) throw Error();
      const r = await fetch("/api/v1/self/wave?slot=A", {
        method: "POST",
        headers: { "x-classroom": "1" },
        body: file,
      });
      if (!r.ok) throw Error();
      const proof: WaveProof = await r.json();
      const expected = new Uint8Array(wave(d)),
        actual = new Uint8Array(await file.arrayBuffer());
      patch({
        wave: proof,
        checked: false,
        matches:
          expected.length === actual.length &&
          expected.every((x, i) => x === actual[i]),
      });
    } catch {
      warn("Không đọc được bản xuất. Chọn WAV PCM tối đa 32 MB.");
    } finally {
      wait(false);
    }
  }
  const [listened, heard] = useState(0);
  function play(id: string) {
    const score = arrangePiece(
      id === "A" && before ? before.data : d,
      id === "Ô" ? d.cursor : 0,
      id === "Ô" ? 1 : 16,
    );
    if (!score.notes.length) {
      warn("Phần này đang trống. Đặt ít nhất một tiếng trước khi nghe.");
      return;
    }
    warn("");
    p.play(score, id, false, undefined, false, () =>
      heard((x) => x | (id === "A" ? 1 : id === "B" ? 2 : 0)),
    );
  }
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if (
        busy ||
        e.repeat ||
        e.altKey ||
        e.metaKey ||
        e.ctrlKey ||
        (e.target as HTMLElement)?.closest("input,select,textarea,dialog")
      )
        return;
      if (e.key === "Escape") p.stop();
      if (e.key === "1" && before) play("A");
      if (e.key === "2") play("B");
      if (
        e.code === "Space" &&
        !(e.target as HTMLElement)?.closest("button,a,summary")
      ) {
        e.preventDefault();
        if (p.playing) p.stop();
        else play("B");
      }
    }
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  });
  const degrees = [1, 2, 3, 4, 5, 6, 7];
  const options = (
    <>
      <option value={0}>–</option>
      {degrees.map((n) => (
        <option key={n} value={n}>
          {n} · {names[tone(d, n) % 12]}
        </option>
      ))}
    </>
  );
  return (
    <>
      <section>
        <div className="fd-row">
          <strong>16 ô · 4/4</strong>
          <small>
            {d.bpm} BPM · {names[d.tonic]} {d.minor ? "thứ" : "trưởng"}
          </small>
          <button disabled={!before || busy} onClick={() => play("A")}>
            1 · A {before && "v" + before.revision}
          </button>
          <button
            className="fd-primary"
            disabled={busy}
            onClick={() => play("B")}
          >
            2 · Nghe B
          </button>
          <button onClick={() => play("Ô")}>Nghe ô</button>
          <button onClick={p.stop}>Dừng</button>
          <small>
            {p.playing ? "Đang nghe " + p.playing : "A đã lưu · B đang sửa"}
          </small>
        </div>
        {error && <p role="alert">{error}</p>}
        {p.deviceError && <p role="alert">{p.deviceError}</p>}
        <fieldset disabled={busy}>
          <div
            ref={strip}
            className={"fd-grid fd-bars" + (p.playing ? " active" : "")}
          >
            {d.bars.map((b, i) => (
              <button
                aria-label={"Ô " + (i + 1)}
                key={i}
                aria-pressed={d.cursor === i}
                onClick={() => {
                  patch({ cursor: i });
                  show("Lưới");
                }}
              >
                {i < 8 ? "A" : "B"}
                {i + 1}
                <br />
                {[
                  b.kick || b.clap,
                  b.bass.some(Boolean),
                  b.harmony,
                  b.melody.some(Boolean),
                ]
                  .map((x) => (x ? "▰" : "·"))
                  .join("")}
              </button>
            ))}
          </div>
          <div className="fd-row">
            {["Lưới", "Sửa và xuất", "Bằng chứng"].map((t) => (
              <button key={t} aria-pressed={tab === t} onClick={() => show(t)}>
                {t}
              </button>
            ))}
          </div>
          {tab === "Lưới" && (
            <>
              <div className="fd-answers">
                <label>
                  Chủ âm
                  <select
                    value={d.tonic}
                    onChange={(e) =>
                      patch({ tonic: +e.target.value as PieceData["tonic"] })
                    }
                  >
                    {[0, 2, 5, 7, 9].map((n) => (
                      <option key={n} value={n}>
                        {names[n]}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Âm giai
                  <select
                    value={+d.minor}
                    onChange={(e) => patch({ minor: !!+e.target.value })}
                  >
                    <option value={0}>Trưởng</option>
                    <option value={1}>Thứ tự nhiên</option>
                  </select>
                </label>
                <label>
                  BPM
                  <select
                    value={d.bpm}
                    onChange={(e) => patch({ bpm: +e.target.value })}
                  >
                    {Array.from({ length: 101 }, (_, i) => (
                      <option key={i}>{i + 60}</option>
                    ))}
                  </select>
                </label>
                <label>
                  Hợp âm · bậc
                  <select
                    value={bar.harmony}
                    onChange={(e) => update({ harmony: +e.target.value })}
                  >
                    {options}
                  </select>
                </label>
              </div>
              <div className="fd-matrix">
                <strong>Ô {d.cursor + 1}</strong>
                {[1, 2, 3, 4].map((i) => (
                  <small key={i}>Phách {i}</small>
                ))}
                {(["kick", "clap", "bass", "melody"] as const).map((k, i) => (
                  <div key={k}>
                    <strong>
                      {["Kick", "Vỗ tay", "Bass", "Giai điệu"][i]}
                    </strong>
                    {[0, 1, 2, 3].map((j) =>
                      k === "kick" || k === "clap" ? (
                        <button
                          key={j}
                          aria-label={
                            (k === "kick" ? "Kick" : "Vỗ tay") + " " + (j + 1)
                          }
                          aria-pressed={!!(bar[k] & (1 << j))}
                          onClick={() => update({ [k]: bar[k] ^ (1 << j) })}
                        >
                          {bar[k] & (1 << j) ? "●" : "–"}
                        </button>
                      ) : (
                        <select
                          key={j}
                          aria-label={
                            (k === "bass" ? "Bass" : "Giai điệu") +
                            " " +
                            (j + 1)
                          }
                          value={bar[k][j]}
                          onChange={(e) =>
                            update({
                              [k]: bar[k].map((n, index) =>
                                index === j ? +e.target.value : n,
                              ),
                            })
                          }
                        >
                          {options}
                        </select>
                      ),
                    )}
                  </div>
                ))}
              </div>
              <div className="fd-row">
                <button
                  disabled={!d.cursor}
                  onClick={() => update(d.bars[d.cursor - 1])}
                >
                  Chép ô trước
                </button>
                {[4, 8].map((n) => (
                  <button
                    key={n}
                    disabled={d.bars
                      .slice(n, n * 2)
                      .some(
                        (b) =>
                          b.kick ||
                          b.clap ||
                          b.harmony ||
                          b.bass.some(Boolean) ||
                          b.melody.some(Boolean),
                      )}
                    onClick={() =>
                      patch({
                        bars: d.bars.map((b, i) =>
                          i >= n && i < n * 2 ? d.bars[i - n] : b,
                        ),
                        cursor: n,
                      })
                    }
                  >
                    Nhân {n} → {2 * n} ô
                  </button>
                ))}
              </div>
            </>
          )}
          {tab === "Sửa và xuất" && (
            <>
              <label>
                Vì sao chuyển hợp âm ở đây?
                <textarea
                  maxLength={500}
                  value={d.rationale}
                  onChange={(e) => patch({ rationale: e.target.value })}
                />
              </label>
              <label>
                Ô đã sửa
                <select
                  value={d.change_bar}
                  onChange={(e) => patch({ change_bar: +e.target.value })}
                >
                  {d.bars.map((_, i) => (
                    <option key={i}>{i + 1}</option>
                  ))}
                </select>
              </label>
              <label>
                So với A, bạn sửa gì và nghe thấy gì?
                <input
                  maxLength={500}
                  value={d.repair}
                  onChange={(e) => patch({ repair: e.target.value })}
                />
              </label>
              <button
                aria-pressed={d.compared}
                disabled={listened !== 3 && !d.compared}
                onClick={() => patch({ compared: !d.compared })}
              >
                Tự kiểm A/B {d.compared ? "✓" : "· nghe hết cả hai"}
              </button>
              <button
                disabled={!arrangePiece(d).notes.length}
                onClick={() =>
                  saveBlob(
                    new Blob([wave(d)], { type: "audio/wav" }),
                    "16-o.wav",
                  )
                }
              >
                Xuất WAV
              </button>
              <label>
                Đo lại WAV trên máy
                <input
                  type="file"
                  accept=".wav"
                  onChange={(e) => {
                    const f = e.target.files?.[0];
                    if (f) void verify(f);
                    e.target.value = "";
                  }}
                />
              </label>
              {d.wave && (
                <>
                  <output>
                    {d.wave.seconds.toFixed(2)} s · {d.wave.rate} Hz ·{" "}
                    {d.matches ? "Khớp lưới" : "Tệp khác bản web"}
                  </output>
                  <button
                    aria-pressed={d.checked}
                    onClick={() => patch({ checked: !d.checked })}
                  >
                    Tự kiểm · đã nghe lại tệp {d.checked ? "✓" : ""}
                  </button>
                </>
              )}
              <button aria-pressed={d.fl} onClick={() => patch({ fl: !d.fl })}>
                Tự kiểm · đã làm trong FL {d.fl ? "✓" : ""}
              </button>
            </>
          )}
          {tab === "Bằng chứng" &&
            (take ? (
              <>
                <label>
                  Phiên bản
                  <select value={view} onChange={(e) => look(+e.target.value)}>
                    {rows.map((r, i) => (
                      <option key={i} value={i}>
                        {r.revision} · {r.submitted ? "Đã nộp" : "Nháp"} ·{" "}
                        {new Date(r.saved).toLocaleString("vi-VN")}
                      </option>
                    ))}
                  </select>
                </label>
                <button
                  onClick={() =>
                    p.play(arrangePiece(take.data), "V" + take.revision, false)
                  }
                >
                  Nghe bản {take.revision}
                </button>
                <p>
                  {support[take.data.support]} · FL{" "}
                  {take.data.fl ? "tự kiểm" : "chưa kiểm"} · Chưa có đánh giá
                  của người nghe
                </p>
                {take.data.rationale && <p>{take.data.rationale}</p>}
                {take.data.repair && <p>{take.data.repair}</p>}
                {take.evidence.map((x) => (
                  <p key={x.title}>
                    <strong>
                      {x.title} · {x.observed ? "Có bằng chứng" : "Chưa đủ"}
                    </strong>{" "}
                    · {x.detail}
                  </p>
                ))}
              </>
            ) : (
              <p>Hãy lưu một bản để xem bằng chứng.</p>
            ))}
        </fieldset>
      </section>
      <aside>
        <h2>Bản nhạc của tôi</h2>
        {!dirty && !busy ? (
          <SwitchBook book={book} open={open} />
        ) : (
          <small>
            {book.profile} / {book.project}
          </small>
        )}
        <p>
          {support[d.support]} ·{" "}
          {dirty
            ? "Có thay đổi"
            : latest
              ? "Bản " + latest.revision
              : "Chưa lưu"}
        </p>
        <label>
          Hỗ trợ tự khai
          <select
            disabled={busy}
            value={d.support}
            onChange={(e) =>
              patch({ support: e.target.value as PieceData["support"] })
            }
          >
            {Object.entries(support).map(([k, title]) => (
              <option key={k} value={k}>
                {title}
              </option>
            ))}
          </select>
        </label>
        <div className="fd-row">
          <button disabled={busy} onClick={() => save(false)}>
            Lưu nháp
          </button>
          <button
            className="fd-primary"
            disabled={busy || (!dirty && !!latest?.submitted)}
            onClick={() => save(true)}
          >
            {before?.submitted ? "Nộp lại" : "Nộp bài"}
          </button>
        </div>
        <p role="status">{message}</p>
        {block.state === "blocked" && (
          <div role="alert">
            Đang sửa bài. <button onClick={block.reset}>Ở lại</button>
            <button disabled={busy} onClick={block.proceed}>
              Bỏ sửa và đi
            </button>
          </div>
        )}
        {tab === "Bằng chứng" && take ? (
          <>
            {firstGap ? (
              <Link
                state={{ resumeStudy: true, book }}
                to={"/learn/self/" + firstGap.lesson}
              >
                Ưu tiên · {firstGap.title} → {firstGap.lesson}
              </Link>
            ) : (
              take.submitted && (
                <Link to="/learn/demo">Tiếp sang demo 60–90 giây</Link>
              )
            )}
            <p>Chỉ đối chiếu lưới và tệp. Chưa đánh giá tính nghệ thuật.</p>
          </>
        ) : (
          <>
            <p>
              Đặt trống, bass, nền hợp âm và giai điệu. Mỗi vạch dưới số ô là
              một lớp theo thứ tự đó.
            </p>
            <p>
              Tạo 8 ô đầu, nhân sang phần hai và đổi một điểm. Lưu A trước khi
              sửa. Nghe cả hai rồi mở Sửa và xuất.
            </p>
            <button
              disabled={busy || d.bars.some((b) => b.kick || b.clap)}
              onClick={useBeat}
            >
              Lấy kick và clap từ Bốn ô nhịp
            </button>
            <p>Chỉ lấy nhịp đã lưu cùng tên sổ. Có thể tự viết từ trống.</p>
            <Link to="/learn/foundation/practice?skill=chord">
              Luyện chuyển hợp âm
            </Link>
          </>
        )}
      </aside>
    </>
  );
}
