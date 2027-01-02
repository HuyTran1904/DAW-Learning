import { useEffect, useMemo, useState } from "react";
import { type Receipt, parseMidi } from "./dawExchange";
import type { Listen, Perform } from "./DawPractice";
import {
  compare,
  groups,
  listenMidi,
  match,
  segment,
  timeAt,
} from "./dawCompare";
import { mediaFile, mediaKey, readMedia, sourceAudio } from "./productionMedia";
import { sha } from "./studyPack";
import type { MidiRegion, WaveProof } from "./models";
import type { AudioPair } from "./productionAudio";
import { Numeric } from "./ProductionControls";

type Take = {
  file?: File;
  m?: MidiRegion;
  w?: WaveProof;
  audio?: AudioPair;
  mid?: string;
  wav?: File;
};
async function restore(r: Receipt, label: string) {
  const missing: string[] = [];
  const take: Take = {};
  if (r.midi) {
    try {
      const f = await mediaFile("mid-" + r.midi);
      if ((await sha(f)) !== r.midi) throw Error("Sai MIDI");
      take.m = await parseMidi(f);
      take.mid = r.midi;
    } catch {
      missing.push("MIDI " + label);
    }
  }
  if (r.wave) {
    try {
      take.audio = await sourceAudio(r.wave);
      take.w = r.wave;
    } catch {
      missing.push("WAV " + label);
    }
  }
  if (r.control) {
    try {
      await mediaFile(mediaKey(r.control));
    } catch {
      missing.push("đối chứng " + label);
    }
  }
  return { take, missing };
}
async function reconnect(files: File[], receipts: Receipt[]) {
  const expected = new Set(
    receipts.flatMap((r) => [
      r.midi && "mid-" + r.midi,
      r.wave && mediaKey(r.wave),
      r.control && mediaKey(r.control),
    ]),
  );
  const pending = new Map<string, File>();
  for (const f of files) {
    const midi = /\.midi?$/i.test(f.name);
    if (midi && f.size > 1048576) throw Error("MIDI tối đa 1 MiB.");
    const id = midi
      ? "mid-" + (await sha(f))
      : mediaKey((await readMedia(f)).proof);
    if (!expected.has(id))
      throw Error("Tệp không thuộc lần này. Kiểm lại bản A và B.");
    pending.set(id, f);
  }
  for (const [id, f] of pending) await mediaFile(id, f);
}
const positions = (m: MidiRegion) =>
  m.tempo
    .map(
      (t) =>
        "phách " +
        +(t.tick / m.ppq).toFixed(3) +
        " · " +
        +(6e7 / t.micros).toFixed(2) +
        " BPM",
    )
    .join(", ") + (m.implicit ? " (tempo đầu mặc định)" : "");
const details = (w: WaveProof) => {
  const ms = (frames?: number | null) =>
    frames == null ? "—" : Math.round((1000 * frames) / w.rate) + " ms";
  return (
    w.seconds.toFixed(3) +
    " s · " +
    w.rate +
    " Hz · " +
    w.channels +
    " kênh · im đầu " +
    ms(w.leading_zero) +
    " · im cuối " +
    ms(w.trailing_zero)
  );
};
const description = (m: MidiRegion, k: string) =>
  groups(m).get(k)?.[0].name || "Track " + k;
export type Panel = {
  e: Receipt;
  previous: Receipt[];
  save: (r: Receipt) => Promise<boolean>;
  open: (r: Receipt) => void;
  perform: Perform;
  play: Listen;
  stop: () => void;
  busy: boolean;
};
export function DawReturn({
  e,
  previous,
  save,
  open,
  perform,
  play,
  stop,
  busy,
}: Panel) {
  const base = previous.find((x) => x.id === (e.parent || e.id))!;
  const saved = e.kind === "return";
  const [a, left] = useState<Take>({}),
    [b, right] = useState<Take>({});
  const [error, warn] = useState(""),
    [pending, loading] = useState(true);
  const [map, set] = useState<Record<string, string>>(e.trackMap ?? {});
  const [control, attach] = useState<WaveProof | undefined>(
    saved ? e.control : undefined,
  );
  const [tiny, show] = useState(e.listen?.tiny ?? false),
    [solo, choose] = useState("");
  const [midi, switchMode] = useState(
    e.listen?.midi ?? (!!e.midi && saved && !e.wave),
  );
  const [offset, align] = useState(e.offset ?? 0),
    [marker, mark] = useState(e.listen?.marker ?? [0, 0]),
    [length, size] = useState(e.listen?.length ?? 8);
  const [loop, repeat] = useState(true),
    [matched, level] = useState(e.matched ?? true);
  const [decision, decide] = useState(e.decision ?? ""),
    [reason, write] = useState(e.reason ?? "");
  const [missing, need] = useState<string[]>([]);
  const [linked, signal] = useState(false);
  async function relink(files: File[]) {
    if (!files.length) return;
    stop();
    warn("");
    loading(true);
    try {
      await reconnect(files, saved ? [base, e] : [base]);
      const source = await restore(base, "A");
      const result = saved ? await restore(e, "B") : undefined;
      left(source.take);
      if (result) right(result.take);
      need([...source.missing, ...(result?.missing ?? [])]);
      signal(true);
    } catch (err) {
      warn((err as Error).message);
    } finally {
      loading(false);
    }
  }
  useEffect(() => {
    let live = true;
    Promise.all([restore(base, "A"), saved ? restore(e, "B") : undefined])
      .then(([source, result]) => {
        if (live) {
          left(source.take);
          if (result) right(result.take);
          need([...source.missing, ...(result?.missing ?? [])]);
        }
      })
      .catch((err) => {
        if (live) warn(err.message);
      })
      .finally(() => {
        if (live) loading(false);
      });
    return () => {
      live = false;
    };
  }, []);
  function assign(file: File | undefined, isMidi: boolean) {
    const draft = isMidi
      ? { ...b, m: undefined, mid: undefined, file: undefined }
      : { ...b, w: undefined, audio: undefined, wav: undefined };
    right(draft);
    warn("");
    mark([0, 0]);
    align(0);
    choose("");
    decide("");
    write("");
    stop();
    if (isMidi) set({});
    if (!file) {
      switchMode(!!draft.m && !draft.w);
      return;
    }
    perform(async () => {
      if (isMidi) {
        const m = await parseMidi(file),
          mid = await sha(file);
        return () => {
          right({ ...draft, m, mid, file });
          set(a.m ? match(a.m, m) : {});
          switchMode(true);
        };
      }
      const x = await readMedia(file);
      return () => {
        right({ ...draft, w: x.proof, audio: x.audio, wav: file });
        switchMode(false);
      };
    });
  }
  const keys = a.m ? [...groups(a.m).keys()] : [],
    targets = b.m ? [...groups(b.m).keys()] : [];
  const changes = useMemo(
    () => (a.m && b.m ? compare(a.m, b.m, map, tiny) : []),
    [a.m, b.m, map, tiny],
  );
  const active = Object.values(map).filter((x) => targets.includes(x));
  const uncertain =
    a.m &&
    b.m &&
    (keys.some((k) => !map[k]) || new Set(active).size !== active.length);
  const digest = [
    b.mid ?? "",
    b.w ? mediaKey(b.w) : "",
    ...(control ? [mediaKey(control)] : []),
  ].join("|");
  const dup = previous.find((x) => x.parent === base.id && x.digest === digest);
  const from = e.plan.first;
  const label = (d: (typeof changes)[number]) =>
    d.layer +
    " · ô " +
    (from + Math.floor(d.beat / 4)) +
    " phách " +
    +((d.beat % 4) + 1).toFixed(4) +
    " · " +
    d.text +
    (d.maybe ? " · kiểm lại" : "");
  const colors = Object.fromEntries(
    keys.map((k) => [map[k], description(a.m!, k)]),
  );
  const start = [marker[0], marker[1] + offset];
  const audio = (t: Take, i: number) =>
    midi && t.m
      ? listenMidi(t.m, solo ? (i ? map[solo] : solo) : "", i ? colors : {})
      : midi
        ? undefined
        : t.audio;
  function audition(t: Take, i: number, layer?: string) {
    try {
      const data = layer && t.m ? listenMidi(t.m, layer) : audio(t, i);
      if (!data) throw Error("Thiếu tệp tương ứng. Chuyển nguồn nghe.");
      play(
        segment(data, layer ? 0 : start[i], length),
        (i ? "B" : "A") + " · " + (layer || (midi ? "MIDI" : "WAV")),
        { repeat: loop, raw: !matched },
      );
    } catch (err) {
      warn((err as Error).message);
    }
  }
  function focus(u: number, v: number) {
    stop();
    mark([u, v]);
    warn("");
  }
  const beyond = (i: number, t: Take) =>
    start[i] < 0 ||
    start[i] >=
      (midi && t.m
        ? timeAt(t.m, t.m.end / t.m.ppq)
        : (t.w?.seconds ?? Infinity));
  const out = beyond(0, a) || beyond(1, b);
  const [limit, more] = useState(16);
  return (
    <fieldset disabled={busy || pending}>
      <h3>
        {saved ? "Bản trả về" : "Nhập bản đã sửa"} · từ lần{" "}
        {previous.indexOf(base) + 1}
      </h3>
      {missing.length > 0 ? (
        <div>
          <p role="status">
            Thiếu {missing.join(", ")}. Chọn tệp đã giải nén từ gói A hoặc tệp B
            đã nộp. Có thể chọn nhiều tệp.
          </p>
          <label>
            Nối lại tệp của lần này
            <input
              type="file"
              multiple
              accept=".mid,.midi,.wav"
              onChange={(ev) => {
                const files = Array.from(ev.target.files ?? []);
                ev.target.value = "";
                void relink(files);
              }}
            />
          </label>
          <small>
            Chỉ nối tệp trùng nội dung đã lưu. Không đổi tên hoặc xuất lại để
            thay thế bản gốc.
          </small>
        </div>
      ) : (
        linked && <output>Đã nối đủ tệp, giữ nguyên lịch sử.</output>
      )}
      {!saved && (
        <>
          {a.m && (
            <label>
              MIDI trả về
              <input
                type="file"
                accept=".mid,.midi"
                onChange={(ev) => assign(ev.target.files?.[0], true)}
              />
            </label>
          )}
          <label>
            WAV trả về
            <input
              disabled={!a.audio}
              type="file"
              accept=".wav"
              onChange={(ev) => assign(ev.target.files?.[0], false)}
            />
          </label>
        </>
      )}
      {base.control && (
        <details>
          <summary>
            Kiểm riêng đối chứng ô {e.plan.control}–{e.plan.controlEnd}
          </summary>
          {!saved && (
            <label>
              Đối chứng trả về (WAV)
              <input
                type="file"
                accept=".wav"
                onChange={(ev) => {
                  const file = ev.target.files?.[0];
                  attach(undefined);
                  if (file)
                    perform(async () => {
                      const { proof } = await readMedia(file);
                      await mediaFile(mediaKey(proof), file);
                      return () => attach(proof);
                    });
                }}
              />
            </label>
          )}
          {[base.control, control].map((w, i) =>
            w ? (
              <button
                key={i}
                onClick={() =>
                  perform(async () => {
                    const x = await sourceAudio(w);
                    return () =>
                      play(x, "Đối chứng " + (i ? "B" : "A"), { repeat: loop });
                  })
                }
              >
                {i ? "B" : "A"} · {details(w)}
              </button>
            ) : null,
          )}
          <p>
            {!control
              ? "Chưa có đối chứng B."
              : mediaKey(control) === mediaKey(base.control)
                ? "Trùng dữ liệu WAV."
                : "Khác dữ liệu hoặc định dạng. Nghe lại trước khi kết luận."}
          </p>
        </details>
      )}
      {error && <output role="alert">{error}</output>}
      {b.m && a.m && (
        <>
          <small>
            A · {a.m.ppq} PPQ · {positions(a.m)}
          </small>
          <small>
            B · {b.m.ppq} PPQ · {positions(b.m)}
          </small>
          {(a.m.controls ||
            b.m.controls ||
            a.m.overlapping ||
            b.m.overlapping) && (
            <p>
              Chỉ so nốt. Bỏ qua điều khiển, ghép nốt chồng cùng cao độ theo thứ
              tự mở.
            </p>
          )}
          {keys.map((k) => (
            <div key={k} className="fd-row">
              <button onClick={() => audition(a, 0, k)}>
                Solo A · {description(a.m!, k)}
              </button>
              <label>
                Ghép lớp B
                <select
                  disabled={saved}
                  value={map[k] || ""}
                  onChange={(ev) => {
                    stop();
                    set({ ...map, [k]: ev.target.value });
                    choose("");
                  }}
                >
                  <option value="">Cần chọn</option>
                  <option value="-">Bỏ qua</option>
                  {targets.map((t) => (
                    <option key={t} value={t}>
                      {description(b.m!, t)} · track/kênh {t}
                    </option>
                  ))}
                </select>
              </label>
              {targets.includes(map[k]) && (
                <button onClick={() => audition(b, 1, map[k])}>
                  Solo B · {description(b.m!, map[k])}
                </button>
              )}
            </div>
          ))}
          {uncertain ? (
            <p>Chọn từng lớp riêng, mỗi đích chỉ dùng một lần.</p>
          ) : (
            <>
              <small>
                So lớp đã ghép · bỏ qua {targets.length - active.length} lớp B.
                Dung sai {tiny ? "gần 0" : "1/480"} phách. Dịch quá một phách có
                thể hiện thành xóa và thêm.
              </small>
              <label>
                <input
                  type="checkbox"
                  checked={tiny}
                  onChange={() => show(!tiny)}
                />{" "}
                Xem thay đổi nhỏ
              </label>
              <h3>{changes.length} thay đổi nốt</h3>
              {changes.slice(0, limit).map((d, i) => (
                <button
                  key={i}
                  onClick={() => {
                    switchMode(true);
                    focus(timeAt(a.m!, d.beat), timeAt(b.m!, d.to));
                  }}
                >
                  {label(d)}
                </button>
              ))}
              {changes.length > limit && (
                <button onClick={() => more(limit + 30)}>Xem thêm</button>
              )}
            </>
          )}
        </>
      )}
      {b.w && a.w && (
        <>
          <small>A · {details(a.w)}</small>
          <small>B · {details(b.w)}</small>
          <p>
            Kiểm lại khoảng nghỉ và đuôi vang bằng tai. WAV không xác định BPM,
            plugin hay lớp riêng.
          </p>
        </>
      )}
      {(b.m || b.w) && (
        <>
          <div className="fd-row">
            {b.m && b.w && (
              <button
                onClick={() => {
                  stop();
                  switchMode(!midi);
                  focus(marker[0], marker[0]);
                }}
              >
                Chuyển sang {midi ? "WAV" : "MIDI"}
              </button>
            )}
            {midi && (
              <label>
                Nghe lớp
                <select
                  value={solo}
                  onChange={(ev) => {
                    stop();
                    choose(ev.target.value);
                  }}
                >
                  <option value="">Toàn bộ</option>
                  {keys
                    .filter((k) => active.includes(map[k]))
                    .map((k) => (
                      <option value={k} key={k}>
                        {description(a.m!, k)}
                      </option>
                    ))}
                </select>
              </label>
            )}
            <Numeric
              label="Mốc giây"
              value={marker[0]}
              min={0}
              max={1800}
              step={0.001}
              change={(n) => focus(n, n)}
            />
            <Numeric
              label="B lệch (s)"
              min={-1800}
              max={1800}
              step={0.001}
              value={offset}
              change={(n) => {
                stop();
                align(n);
              }}
            />
            <Numeric
              label="Nghe (s)"
              min={0.1}
              max={240}
              step={0.1}
              value={length}
              change={(n) => {
                stop();
                size(n);
              }}
            />
          </div>
          {out && <output>Ngoài thời lượng. Cần căn lại, giữ mốc gốc.</output>}
          <div className="fd-row">
            <button disabled={out} onClick={() => audition(a, 0)}>
              Nghe A · {start[0].toFixed(3)} s
            </button>
            <button disabled={out} onClick={() => audition(b, 1)}>
              Nghe B · {start[1].toFixed(3)} s
            </button>
            <label>
              <input
                type="checkbox"
                checked={loop}
                onChange={() => {
                  stop();
                  repeat(!loop);
                }}
              />{" "}
              Lặp để chuyển tại chỗ
            </label>
            <label>
              <input
                type="checkbox"
                checked={matched}
                onChange={() => {
                  stop();
                  level(!matched);
                }}
              />{" "}
              Cân RMS gần đúng khi nghe
            </label>
          </div>
          <small>
            {midi
              ? "Tiếng MIDI minh họa, mốc nốt theo tempo từng bản."
              : "Mốc WAV tính theo giây."}{" "}
            Nghe ở mức nhỏ. Đổi tệp sẽ tính lại phép đo.
          </small>
          {dup && !saved ? (
            <button onClick={() => open(dup)}>
              Trùng nội dung · mở bản đã có
            </button>
          ) : (
            <>
              <label>
                Cách hiểu
                <select
                  disabled={saved}
                  value={decision}
                  onChange={(ev) => decide(ev.target.value)}
                >
                  <option value="">Chọn sau khi nghe</option>
                  {[
                    "Đây là chỉnh sửa có chủ ý",
                    "Tôi muốn thử lại",
                    "Chưa xác định",
                  ].map((x) => (
                    <option key={x}>{x}</option>
                  ))}
                </select>
              </label>
              <label>
                Tác dụng và điều đánh đổi
                <input
                  readOnly={saved}
                  value={reason}
                  onChange={(ev) => write(ev.target.value)}
                  maxLength={600}
                />
              </label>
              {!saved && (
                <button
                  disabled={!decision || !!uncertain || out}
                  onClick={() =>
                    perform(async () => {
                      if (b.file) await mediaFile("mid-" + b.mid, b.file);
                      if (b.wav) await mediaFile(mediaKey(b.w!), b.wav);
                      return () => {
                        void save({
                          id: crypto.randomUUID(),
                          kind: "return",
                          plan: e.plan,
                          parent: base.id,
                          midi: b.mid,
                          wave: b.w,
                          digest,
                          trackMap: map,
                          offset,
                          matched,
                          control,
                          listen: { marker, length, midi, tiny },
                          decision,
                          reason,
                          delta: [
                            ...(b.m
                              ? [
                                  changes.length +
                                    " thay đổi trên " +
                                    active.length +
                                    " lớp ghép",
                                ]
                              : []),
                            ...(b.w ? [details(b.w)] : []),
                            ...changes.slice(0, 100).map(label),
                          ],
                        });
                      };
                    })
                  }
                >
                  Lưu bản trả về
                </button>
              )}
            </>
          )}
        </>
      )}
      {saved && (
        <button onClick={() => open(base)}>
          Nhập bản khác từ lần xuất này
        </button>
      )}
    </fieldset>
  );
}
