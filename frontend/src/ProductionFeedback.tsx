import { useState } from "react";
import type { PageRow } from "./models";
import { duration, type ProductionData } from "./productionDelivery";
import { Choice, Numeric } from "./ProductionControls";
import {
  authors,
  decisions,
  region,
  mergeNote,
  acceptNote,
  fileId,
  snapshot,
  type Feedback,
  type Action,
} from "./productionReview";
import { saveBlob } from "./song";

export type Audition = (
  d: ProductionData,
  label: string,
  from?: number,
  seconds?: number,
  repeat?: boolean,
) => void;
export function ProductionFeedback({
  rows,
  d,
  change,
  listen,
  stop,
}: {
  rows: PageRow[];
  d: ProductionData;
  change: (p: Partial<ProductionData>) => void;
  listen: Audition;
  stop: () => void;
}) {
  const [a, first] = useState(1),
    [b, second] = useState(rows.length);
  const [start, at] = useState(0),
    [end, to] = useState(0),
    [bars, unit] = useState(false);
  const [author, by] = useState(authors[0]),
    [observation, hear] = useState(""),
    [wish, ask] = useState("");
  const [blind, hide] = useState(false),
    [flip, swap] = useState(false),
    [message, say] = useState("");
  const [busy, wait] = useState(false),
    [pick, select] = useState(0);
  const notes = d.feedback ?? [],
    f = notes[pick],
    project = d.projectId ?? "";
  const page = (v: number) => snapshot(rows, v);
  const before = page(a),
    after = page(b),
    base = f && page(f.note.revision);
  const canUseBars = !before.external && (!blind || !after.external);
  const action = f?.actions.find((x) => x.revision === b);
  const coords = f && region(f.note, base);
  const number = (v: number) => "Bản " + v;
  const selectVersion = (
    label: string,
    v: number,
    set: (x: number) => void,
  ) => (
    <label>
      {label}
      <select
        value={v}
        onChange={(e) => {
          stop();
          set(+e.target.value);
        }}
      >
        {rows.map((r) => (
          <option key={r.revision} value={r.revision}>
            {number(r.revision)} · {page(r.revision).text.version}
          </option>
        ))}
      </select>
    </label>
  );
  function update(next: Feedback[]) {
    change({ feedback: next });
  }
  function edit(p: Partial<Action>) {
    const next = {
      revision: b,
      position: -1,
      control: -1,
      decision: decisions[0],
      why: "",
      heard: false,
      confirmed: false,
      ...action,
      ...p,
    };
    update(
      notes.map((x) =>
        x !== f
          ? x
          : {
              ...f,
              actions: [...x.actions.filter((y) => y.revision !== b), next],
            },
      ),
    );
  }
  async function add(file?: File) {
    wait(true);
    say("");
    try {
      if (file && file.size > 16384) throw Error("Phiếu quá lớn.");
      const rev = blind && flip ? b : a;
      const id = project || crypto.randomUUID();
      const raw = file
        ? JSON.parse(await file.text())
        : {
            id: crypto.randomUUID(),
            project: id,
            revision: rev,
            file: await fileId(page(rev)),
            start,
            end: end || start,
            unit: bars && canUseBars ? "Ô" : "Giây",
            observation,
            wish,
            author,
          };
      const note = await acceptNote(raw, id, rows);
      const next = mergeNote(notes, note);
      if (next !== notes) change({ projectId: id, feedback: next });
      select(next.findIndex((x) => x.note.id === note.id));
      say(
        next === notes
          ? "Đã có nhận xét này."
          : "Đã ghi trong nháp. Lưu phiên bản để giữ trong sổ.",
      );
      hide(false);
      hear("");
      ask("");
    } catch (e) {
      say(
        e instanceof SyntaxError
          ? "Không đọc được phiếu."
          : (e as Error).message,
      );
    } finally {
      wait(false);
    }
  }
  const pos = action?.position ?? -1,
    control = action?.control ?? -1;
  const mapped =
    pos >= 0 &&
    pos < duration(after) &&
    pos + coords?.end - coords?.start <= duration(after);
  const canCheck =
    mapped &&
    f.note.revision !== b &&
    control >= 0 &&
    control < Math.min(duration(base ?? after), duration(after)) &&
    Math.abs(control - pos) > 0.05 &&
    Math.abs(control - coords.start) > 0.05;
  function playSpot(onB: boolean, repeat = false) {
    const start = onB ? pos : coords.start,
      from = Math.max(start - 1, 0);
    listen(
      onB ? after : base,
      onB ? "Sau" : "Gốc",
      from,
      start - from + coords.end - coords.start + 1,
      repeat,
    );
  }
  return (
    <fieldset className="feedback-work" disabled={busy}>
      <h3>Bản nghe góp ý</h3>
      {!blind && (
        <div className="fd-row">
          {selectVersion("Bản nghe gốc", a, first)}
          {selectVersion("Bản sau để đối chiếu", b, second)}
        </div>
      )}
      <div className="fd-row">
        <button onClick={() => listen(blind && flip ? after : before, "A")}>
          Nghe toàn A
        </button>
        <button onClick={() => listen(blind && flip ? before : after, "B")}>
          Nghe toàn B
        </button>
        <button
          disabled={a === b}
          aria-pressed={blind}
          onClick={() => {
            stop();
            say("");
            unit(false);
            at(0);
            to(0);
            hide(!blind);
            swap(crypto.getRandomValues(new Uint8Array(1))[0] < 128);
          }}
        >
          {blind ? "Hủy lượt ẩn tên" : "Đảo và ẩn tên A/B"}
        </button>
      </div>
      <small>
        Góp ý cho A. Chỉ bù RMS khi nghe, giới hạn đỉnh có thể làm hai bên còn
        lệch. Không đổi bản xuất.
      </small>
      <div className="fd-row">
        <Choice
          label="Người nhận xét"
          value={author}
          list={authors}
          change={by}
        />
        <Choice
          label="Mốc góp ý"
          value={bars && canUseBars ? "Ô" : "Giây"}
          list={!canUseBars ? ["Giây"] : ["Giây", "Ô"]}
          change={(x) => {
            unit(x === "Ô");
            at(x === "Ô" ? 1 : 0);
            to(0);
          }}
        />
        <Numeric
          label="Từ mốc"
          value={start}
          min={bars ? 1 : 0}
          max={300}
          step={bars ? 1 : 0.01}
          change={at}
        />
        <Numeric
          label="Đến (0 nếu một điểm)"
          value={end}
          min={0}
          max={300}
          step={bars ? 1 : 0.01}
          change={to}
        />
      </div>
      <div className="fd-answers">
        <label>
          Điều nghe thấy
          <input
            maxLength={320}
            value={observation}
            onChange={(e) => hear(e.target.value)}
          />
        </label>
        <label>
          Muốn thay đổi gì
          <input
            maxLength={320}
            value={wish}
            onChange={(e) => ask(e.target.value)}
          />
        </label>
      </div>
      <div className="fd-row">
        <button onClick={() => add()}>Chốt nhận xét A</button>
        {!blind && (
          <label className="fd-wave-file">
            Nhập phiếu góp ý
            <input
              type="file"
              accept=".json"
              onChange={(e) => {
                const file = e.target.files?.[0];
                e.target.value = "";
                if (file) void add(file);
              }}
            />
          </label>
        )}
      </div>
      <output role="status">{message}</output>
      {!blind && f && (
        <>
          <p>{notes.length} nhận xét · Chọn để nghe từ trước mốc</p>
          {notes.map((x, i) => (
            <button
              key={x.note.id}
              aria-pressed={i === pick}
              onClick={() => {
                select(i);
                const g = page(x.note.revision),
                  r = region(x.note, g);
                listen(g, "Góp ý", r.from, r.seconds);
              }}
            >
              {number(x.note.revision)} · {x.note.start}–{x.note.end}{" "}
              {x.note.unit} · {x.note.observation}
            </button>
          ))}
          <p>
            {f.note.author} · {f.note.wish}
          </p>
          <button
            onClick={() =>
              saveBlob(
                new Blob([JSON.stringify(f.note, null, 2)]),
                "gop-y.json",
              )
            }
          >
            Xuất phiếu đang chọn
          </button>
          <details>
            <summary>Đề xuất sửa phiếu này</summary>
            <p>
              Điền câu sửa vào hai ô nhận xét phía trên. Bản sửa giữ nguyên mốc
              và mã để người nhận chọn giữa hai nội dung.
            </p>
            <button
              disabled={!observation.trim() || !wish.trim()}
              onClick={() =>
                saveBlob(
                  new Blob([
                    JSON.stringify(
                      { ...f.note, observation, wish, author },
                      null,
                      2,
                    ),
                  ]),
                  "gop-y-sua.json",
                )
              }
            >
              Xuất phương án nhận xét
            </button>
          </details>
          {f.alternatives.map((n, i) => (
            <p key={i}>
              Cùng mã · {n.observation} · {n.wish}{" "}
              <button
                onClick={() =>
                  update(
                    notes.map((x) =>
                      x === f
                        ? {
                            note: n,
                            alternatives: [
                              f.note,
                              ...f.alternatives.filter((z) => z !== n),
                            ],
                            actions: [],
                          }
                        : x,
                    ),
                  )
                }
              >
                Dùng nội dung này và đối chiếu lại
              </button>
            </p>
          ))}
          <h3>
            {number(f.note.revision)} → {number(b)} ·{" "}
            {mapped ? "Đã đặt mốc" : "Chưa đối chiếu"}
          </h3>
          <div className="fd-row">
            <button onClick={() => playSpot(false, true)}>Lặp gốc</button>
            <button
              disabled={coords.end >= duration(after)}
              onClick={() =>
                edit({ position: coords.start, heard: false, confirmed: false })
              }
            >
              Cùng vị trí giây
            </button>
            <Numeric
              label="Căn mốc sau (s)"
              value={pos}
              min={-1}
              max={300}
              step={0.01}
              change={(x) =>
                edit({ position: x, heard: false, confirmed: false })
              }
            />
            <button disabled={!mapped} onClick={() => playSpot(true, true)}>
              Lặp sau
            </button>
          </div>
          {f.note.revision === b && (
            <p>Chọn một bản sau khác bản gốc để kiểm thay đổi.</p>
          )}
          <small>
            −1 là chưa đặt. Nếu đổi độ dài, nghe riêng rồi căn lại. Mốc gốc luôn
            được giữ.
          </small>
          <div className="fd-row">
            <Numeric
              label="Đoạn đối chứng (s)"
              value={control}
              min={-1}
              max={300}
              step={0.01}
              change={(x) =>
                edit({ control: x, heard: false, confirmed: false })
              }
            />
            <button
              disabled={!canCheck}
              onClick={() => listen(base, "Đối chứng gốc", control, 2)}
            >
              Đối chứng gốc
            </button>
            <button
              disabled={!canCheck}
              onClick={() => listen(after, "Đối chứng sau", control, 2)}
            >
              Đối chứng sau
            </button>
          </div>
          <div className="fd-row">
            <Choice
              label="Quyết định cho bản sau"
              list={decisions}
              value={action?.decision ?? decisions[0]}
              change={(x) => edit({ decision: x, confirmed: false })}
            />
            <label>
              Lý do xử lý
              <input
                maxLength={320}
                value={action?.why ?? ""}
                onChange={(e) =>
                  edit({ why: e.target.value, confirmed: false })
                }
              />
            </label>
          </div>
          <label className="prod-box">
            <input
              type="checkbox"
              disabled={!canCheck || !action?.why.trim()}
              checked={!!action?.heard}
              onChange={(e) =>
                edit({ heard: e.target.checked, confirmed: false })
              }
            />
            Tôi đã nghe kiểm lại cả hai đoạn
          </label>
          <label className="prod-box">
            <input
              type="checkbox"
              disabled={!canCheck || !action?.heard}
              checked={!!action?.confirmed}
              onChange={(e) => edit({ confirmed: e.target.checked })}
            />
            Người nghe đã xác nhận riêng ý này (tự ghi)
          </label>
        </>
      )}
    </fieldset>
  );
}
