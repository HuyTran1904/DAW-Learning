import { useState } from "react";
import {
  combine,
  roles,
  stimulus,
  drills,
  trial,
  type Stem,
} from "./dawMixing";
import { segment } from "./dawCompare";
import { mediaFile, mediaKey, readMedia, sourceAudio } from "./productionMedia";
import { stemNames } from "./productionDelivery";
import type { Source } from "./dawExchange";
import { Numeric } from "./ProductionControls";
import type { Panel } from "./DawReturn";

export function DawMix({
  src,
  play,
  perform,
  busy,
  stop,
  e,
  save,
}: Panel & { src: Source }) {
  const [parts, set] = useState<Record<string, Stem>>({}),
    [undo, back] = useState<typeof parts>();
  const [mono, sum] = useState(false),
    [loop, repeat] = useState(true),
    [sure, confirm] = useState(false);
  const [start, move] = useState(0),
    [len, size] = useState(8),
    [note, write] = useState(e.stemSettings ? (e.reason ?? "") : "");
  const stems = src.d.check?.stems;
  const rows = Object.values(parts);
  function change(next: typeof parts) {
    stop();
    back(parts);
    set(next);
  }
  function load(role: string, f?: File) {
    if (!f) return;
    confirm(false);
    perform(async () => {
      const { audio, proof } = await readMedia(f);
      if (rows.some((s) => mediaKey(s.proof) === mediaKey(proof)))
        throw Error("Tệp này đã gán lớp.");
      await mediaFile(mediaKey(proof), f);
      return () =>
        change({
          ...parts,
          [role]: { audio, proof, offset: 0, db: 0, mute: false },
        });
    });
  }
  function hear(role?: string) {
    perform(async () => {
      const mix = combine(
        role ? [{ ...parts[role], mute: false }] : rows,
        start,
        len,
        mono,
      );
      return () => play(mix, role || "Ghép stem", { repeat: loop });
    });
  }
  const mixed =
    new Set(
      rows.map((x) =>
        [
          x.proof.channels,
          x.proof.rate,
          x.proof.seconds,
          x.proof.leading_zero,
          x.proof.trailing_zero,
        ].join("-"),
      ),
    ).size > 1;
  return (
    <details open={!!e.stemSettings}>
      <summary>Thử trên dự án · ghép stem</summary>
      <fieldset disabled={busy}>
        <p>
          {src.label} · Chỉ chọn tệp cùng phiên bản. Mono phát ra hai bên. Đặt
          độ trễ cho lớp vào sớm, giữ nguyên dữ liệu gốc.
        </p>
        {e.stemSettings && (
          <button
            onClick={() =>
              perform(async () => {
                const next: typeof parts = {};
                for (const [role, x] of Object.entries(e.stemSettings!))
                  next[role] = { ...x, audio: await sourceAudio(x.proof) };
                return () => {
                  change(next);
                  confirm(false);
                  move(e.stemRegion?.start ?? 0);
                  size(e.stemRegion?.len ?? 8);
                  sum(e.stemRegion?.mono ?? false);
                };
              })
            }
          >
            Mở lại vùng mix đã lưu
          </button>
        )}
        {stems && Object.keys(stems).length > 0 && (
          <button
            onClick={() =>
              perform(async () => {
                const next: typeof parts = {};
                for (const [i, key] of stemNames.entries()) {
                  const proof = stems[key];
                  if (proof)
                    next[roles[i]] = {
                      proof,
                      audio: await sourceAudio(proof),
                      db: 0,
                      mute: false,
                      offset: 0,
                    };
                }
                return () => {
                  change(next);
                  confirm(false);
                };
              })
            }
          >
            Nạp stem đã lưu cùng bản
          </button>
        )}
        {roles.map((role) => {
          const x = parts[role];
          const patch = (v: Partial<Stem>) =>
            change({ ...parts, [role]: { ...x, ...v } });
          return (
            <div key={role}>
              <label>
                {role} · {x ? "Đổi WAV" : "Thiếu stem"}
                <input
                  type="file"
                  accept=".wav"
                  onChange={(ev) => load(role, ev.target.files?.[0])}
                />
              </label>
              {x && (
                <>
                  <small>
                    {x.proof.rate} Hz · {x.proof.channels} kênh ·{" "}
                    {x.proof.seconds.toFixed(3)} s · im đầu/cuối (mẫu){" "}
                    {x.proof.leading_zero ?? "—"}/{x.proof.trailing_zero ?? "—"}
                  </small>
                  <div className="fd-row">
                    <button onClick={() => hear(role)}>Solo {role}</button>
                    <button
                      aria-pressed={x.mute}
                      onClick={() => patch({ mute: !x.mute })}
                    >
                      {x.mute ? "Mở" : "Tắt"} {role}
                    </button>
                    <Numeric
                      label={"Trễ " + role + " (s)"}
                      value={x.offset}
                      min={0}
                      max={1800}
                      step={0.001}
                      change={(offset) => patch({ offset })}
                    />
                    <Numeric
                      label={role + " (dB)"}
                      value={x.db}
                      min={-48}
                      max={6}
                      step={0.5}
                      change={(db) => patch({ db })}
                    />
                    <button
                      onClick={() => {
                        const next = { ...parts };
                        delete next[role];
                        change(next);
                        confirm(false);
                      }}
                    >
                      Gỡ {role}
                    </button>
                  </div>
                </>
              )}
            </div>
          );
        })}
        {mixed && (
          <p>
            Thông số khác nhau. Kiểm gốc, im đầu và đuôi từng lớp. Không tự căn
            hoặc cắt.
          </p>
        )}
        <label>
          <input
            type="checkbox"
            checked={sure}
            onChange={() => confirm(!sure)}
          />{" "}
          Đã kiểm cùng bản và điểm đầu
        </label>
        <div className="fd-row">
          <Numeric
            label="Bắt đầu (s)"
            value={start}
            min={0}
            max={1800}
            step={0.01}
            change={move}
          />
          <Numeric
            label="Độ dài (s)"
            value={len}
            min={0.1}
            max={45}
            step={0.1}
            change={size}
          />
          <button
            onClick={() => {
              stop();
              sum(!mono);
            }}
          >
            Kênh · {mono ? "Mono" : "Stereo"}
          </button>
          <button
            onClick={() => {
              stop();
              repeat(!loop);
            }}
          >
            Lặp · {loop ? "Có" : "Không"}
          </button>
          <button disabled={!sure || !rows.length} onClick={() => hear()}>
            Nghe ghép
          </button>
          <button
            disabled={!undo}
            onClick={() => {
              if (undo) {
                stop();
                set(undo);
                back(undefined);
                confirm(false);
              }
            }}
          >
            Hoàn tác
          </button>
        </div>
        <label>
          Tự nhận xét về vùng nghe
          <input
            maxLength={350}
            value={note}
            onChange={(ev) => write(ev.target.value)}
          />
        </label>
        <button
          disabled={!note.trim() || !sure || !rows.length}
          onClick={() =>
            void save({
              id: crypto.randomUUID(),
              plan: { ...e.plan, lesson: 5 },
              kind: "web",
              reason: note,
              decision: "Tự thử stem",
              stemRegion: { start, len, mono },
              stemSettings: Object.fromEntries(
                Object.entries(parts).map(([k, x]) => [
                  k,
                  { proof: x.proof, mute: x.mute, offset: x.offset, db: x.db },
                ]),
              ),
              delta: [
                start + " s · " + len + " s",
                ...Object.entries(parts).map(
                  ([k, x]) =>
                    k +
                    " · " +
                    x.db +
                    " dB · trễ " +
                    x.offset +
                    " s" +
                    (x.mute ? " · tắt" : ""),
                ),
              ],
            })
          }
        >
          Lưu nhận xét mix
        </button>
      </fieldset>
    </details>
  );
}

export function BlindMix({
  play,
  stop,
  e,
  previous,
  save,
  busy,
  deviceFailed,
  slot,
}: Panel & { deviceFailed: boolean; slot: string }) {
  const storeKey = "blind-" + slot;
  function begin() {
    const latest = Math.max(-1, ...previous.map((x) => x.drill?.turn ?? -1));
    try {
      if (localStorage.getItem(storeKey) === String(latest + 1))
        return latest + 1;
    } catch {
      /* User may disable storage. */
    }
    return e.drill?.turn ?? latest + 1;
  }
  const [n, next] = useState(begin);
  const { side, index, control } = trial(n),
    task = drills[index];
  const [mono, sum] = useState(false),
    [choice, pick] = useState(""),
    [layer, select] = useState(""),
    [at, set] = useState(0);
  const [heard, hear] = useState(""),
    [fault, report] = useState(false),
    [gain, adjust] = useState(0);
  const result = previous.find((r) => r.drill?.turn === n);
  const same = "Không nghe thấy khác biệt";
  function listen(label: string, excerpt = false) {
    const audio = stimulus(
      index,
      !control && label === side,
      mono,
      result ? gain : 0,
    );
    play(
      excerpt ? segment(audio, task.at, index === 1 ? 1.5 : 1) : audio,
      "Bản " + label,
      { raw: true, repeat: true },
    );
    hear(heard + label);
    report(false);
  }
  const correct = control
    ? choice === same
    : choice === side && at === task.at && layer === task.layer;
  return (
    <details
      open={!!e.drill}
      onToggle={(ev) => {
        if (!ev.currentTarget.open) stop();
      }}
    >
      <summary>Nghe ẩn tên · thử tai mix</summary>
      <p>{task.task} Có thể hai bản giống nhau. Giữ mức loa nhỏ và ổn định.</p>
      <div className="fd-row">
        {["A", "B"].map((x) => (
          <button key={x} onClick={() => listen(x)}>
            Bản {x}
          </button>
        ))}
        <button
          onClick={() => {
            stop();
            sum(!mono);
          }}
        >
          Đầu ra · {mono ? "Mono" : "Stereo"}
        </button>
      </div>
      {result ? (
        <>
          <output>
            {result.drill?.correct ? "Khớp đáp án kỹ thuật" : "Thử nghe lại"} ·{" "}
            {control ? "Hai bản giống nhau." : "Bản " + side + " · " + task.why}
          </output>
          <small>
            Bạn chọn {result.decision}. Không chấm sở thích hoặc khả năng tự
            sửa.
          </small>
          {!control && index === 0 && (
            <Numeric
              label="Fader nền (dB)"
              min={-12}
              max={3}
              value={gain}
              change={(v) => {
                stop();
                adjust(v);
              }}
            />
          )}
          <div className="fd-row">
            {["A", "B"].map((x) => (
              <button key={x} onClick={() => listen(x, true)}>
                Nghe lại vùng {x}
              </button>
            ))}
            <button
              onClick={() => {
                stop();
                const value =
                  Math.max(n, ...previous.map((x) => x.drill?.turn ?? -1)) + 1;
                next(value);
                try {
                  localStorage.setItem(storeKey, String(value));
                } catch {
                  /* Session only. */
                }
                hear("");
                pick("");
                select("");
                set(0);
                adjust(0);
                sum(false);
              }}
            >
              Lượt nghe khác
            </button>
          </div>
        </>
      ) : (
        <>
          <label>
            Chọn bản
            <select value={choice} onChange={(ev) => pick(ev.target.value)}>
              <option value="">Chọn sau khi so</option>
              <option>A</option>
              <option>B</option>
              <option>{same}</option>
            </select>
          </label>
          {choice !== same && (
            <div className="fd-row">
              <label>
                Lớp nghe thấy
                <select
                  value={layer}
                  onChange={(ev) => select(ev.target.value)}
                >
                  <option value="">Chọn lớp</option>
                  {roles.map((x) => (
                    <option key={x}>{x}</option>
                  ))}
                </select>
              </label>
              <Numeric
                label="Mốc gần nhất (s)"
                value={at}
                min={0}
                max={3}
                change={set}
              />
            </div>
          )}
          <button
            disabled={
              busy ||
              deviceFailed ||
              fault ||
              !heard.includes("A") ||
              !heard.includes("B") ||
              !choice ||
              (choice !== same && !layer)
            }
            onClick={() => {
              stop();
              void save({
                kind: "web",
                id: crypto.randomUUID(),
                plan: { ...e.plan, lesson: 5 },
                drill: { turn: n, correct },
                decision:
                  choice === same
                    ? same
                    : choice + " · " + layer + " · " + at + " s",
                delta: [control ? "Cặp giống nhau" : task.why],
              });
            }}
          >
            Đối chiếu đáp án
          </button>
          <button
            onClick={() => {
              stop();
              hear("");
              report(true);
            }}
          >
            Thiết bị có vấn đề
          </button>
          {fault && (
            <output>
              Đã tạm dừng, không chấm. Kiểm thiết bị rồi nghe lại A và B.
            </output>
          )}
        </>
      )}
    </details>
  );
}
