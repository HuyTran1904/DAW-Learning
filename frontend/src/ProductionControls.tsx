import { Link } from "react-router-dom";
import {
  type Mix,
  type Section,
  type Track,
  events,
  triadRoot,
  mapOf,
  tracks,
  bars,
  lengthOf,
  patchDefault,
} from "./productionAudio";
import { names } from "./FoundationSound";
import type { PieceData } from "./models";

export function Numeric({
  label,
  value,
  min,
  max,
  change,
  step = 1,
}: {
  label: string;
  value: number;
  min: number;
  max: number;
  step?: number;
  change: (n: number) => void;
}) {
  return (
    <label>
      {label}
      <input
        type="number"
        min={min}
        max={max}
        step={step}
        key={value}
        defaultValue={value}
        onBlur={(e) => {
          const n = e.target.valueAsNumber;
          const v = Number.isFinite(n)
            ? Math.min(max, Math.max(min, Math.round(n / step) * step))
            : value;
          e.target.value = String(v);
          if (v !== value) change(v);
        }}
        onKeyDown={(e) => {
          if (e.key === "Enter") e.currentTarget.blur();
        }}
      />
    </label>
  );
}
export function Choice({
  label,
  value,
  list,
  change,
}: {
  label: string;
  value: string;
  list: readonly string[];
  change: (v: string) => void;
}) {
  return (
    <label>
      {label}
      <select value={value} onChange={(e) => change(e.target.value)}>
        {list.map((x) => (
          <option key={x}>{x}</option>
        ))}
      </select>
    </label>
  );
}
type Props = {
  stage: number;
  m: Mix;
  update: (p: Partial<Mix>, capture?: boolean) => void;
  cue: number;
  seek: (n: number) => void;
};
export function Controls({ stage, m, update, cue, seek }: Props) {
  const d = m.piece,
    i = Math.min(15, cue - 1),
    b = d.bars[i],
    group = events(m, i);
  const adjust = (p: Partial<PieceData>) => update({ piece: { ...d, ...p } });
  const low = group.filter((n) => n.layer === "Bass");
  const kick = group.filter((n) => n.layer === "Kick");
  const harmony = group.filter((n) => n.layer === "Nền");
  const line = group.filter((n) => n.layer === "Dẫn");
  const modify = (p: Partial<typeof b>) =>
    adjust({ bars: d.bars.map((v, j) => (i === j ? { ...v, ...p } : v)) });
  const num = (key: keyof Mix, label: string, min: number, max: number) => (
    <Numeric
      label={label}
      min={min}
      max={max}
      value={Number(m[key])}
      change={(v) => update({ [key]: v })}
    />
  );
  const toggle = (key: keyof Mix, label: string) => (
    <button aria-pressed={!!m[key]} onClick={() => update({ [key]: !m[key] })}>
      {label}
    </button>
  );
  function section(j: number, patch: Partial<Section>) {
    update({
      sections: m.sections.map((s, k) => (k === j ? { ...s, ...patch } : s)),
    });
  }
  const rows = mapOf(m);
  const repeated = m.sections.flatMap((s, j) =>
    m.sections
      .slice(0, j)
      .some(
        (a) => a.from === s.from && a.bars === s.bars && a.shape === s.shape,
      )
      ? [s.name]
      : [],
  );
  return (
    <>
      {stage <= 4 && (
        <div className="fd-row">
          <Numeric
            label="Ô nguồn"
            min={1}
            max={16}
            value={i + 1}
            change={seek}
          />
          {stage <= 2 && (
            <Choice
              label="Áp dụng"
              list={["Cả 16 ô", "Tám ô đầu", "Tám ô sau"]}
              value={
                ["Cả 16 ô", "Tám ô đầu", "Tám ô sau"][
                  stage === 2 ? (m.bassScope ?? m.scope) : m.scope
                ]
              }
              change={(x) =>
                update({
                  [stage === 2 ? "bassScope" : "scope"]: [
                    "Cả 16 ô",
                    "Tám ô đầu",
                    "Tám ô sau",
                  ].indexOf(x),
                })
              }
            />
          )}
          <Link to="/learn/foundation/keys">Phòng phím</Link>
          <Link to="/learn/foundation/degree">Dựng theo bậc</Link>
        </div>
      )}
      {stage === 0 && (
        <div className="fd-row">
          <Numeric
            label="BPM"
            min={60}
            max={160}
            value={d.bpm}
            change={(bpm) => adjust({ bpm })}
          />
          <Choice
            label="Chủ âm"
            value={names[d.tonic]}
            list={[0, 2, 5, 7, 9].map((x) => names[x])}
            change={(v) =>
              adjust({ tonic: names.indexOf(v) as PieceData["tonic"] })
            }
          />
          <button
            aria-pressed={d.minor}
            onClick={() => adjust({ minor: !d.minor })}
          >
            {d.minor ? "Thứ" : "Trưởng"}
          </button>
          <small>Đổi chủ âm giữ nguyên phím trong đoạn nhập.</small>
        </div>
      )}
      {stage === 1 && (
        <>
          <div className="fd-row">
            <Choice
              label="Hi-hat"
              list={["Tắt", "16 bước", "8 bước", "4 bước"]}
              value={m.hats ? 16 / m.hats + " bước" : "Tắt"}
              change={(s) =>
                update({ hats: s === "Tắt" ? 0 : 16 / parseInt(s) })
              }
            />
            {num("swings", "Swing %", 0, 50)}
            {num("nudge", "Lệch xung", -48, 48)}
            {num("force", "Lực đánh", 1, 127)}
            {toggle("offbeat", "Đảo phách")}
            {toggle("omit", "Nghỉ phách 3")}
            {toggle("fill", "Báo chuyển ô 8")}
          </div>
          <div className="fd-matrix">
            {(["kick", "clap"] as const).map((k) => (
              <div key={k}>
                <b>{k}</b>
                {[0, 1, 2, 3].map((j) => (
                  <button
                    key={j}
                    aria-pressed={!!(b[k] & (1 << j))}
                    onClick={() => modify({ [k]: b[k] ^ (1 << j) })}
                  >
                    {k} {j + 1}
                  </button>
                ))}
              </div>
            ))}
          </div>
          <Numeric
            label="Nhấn phách · 0 bỏ nhấn"
            min={0}
            max={4}
            value={b.accent ?? 0}
            change={(accent) => modify({ accent })}
          />
          <p>
            {!kick.some((n) => n.tick === 0)
              ? "Ô " +
                (i + 1) +
                " thiếu kick ở phách 1. Gõ qua chỗ nghỉ trước khi thêm."
              : "Nghe cú đầu sau khoảng nghỉ."}{" "}
            {m.fill
              ? "Ô 8 · phách 4 · bước 16 có vỗ báo chuyển. So với cú đầu vòng sau."
              : ""}
          </p>
        </>
      )}
      {stage === 2 && (
        <>
          <div className="fd-row">
            <Choice
              label="Bass"
              value={m.bassMode}
              list={["Gốc đã viết", "Bám gốc", "Bám đáy"]}
              change={(bassMode) => update({ bassMode })}
            />
            {num("bassLength", "Độ dài · xung", 60, 1440)}
            {num("bassOct", "Quãng tám", -1, 1)}
            {toggle("space", "Nghỉ nửa sau")}
          </div>
          <output>
            Ô {i + 1} ·{" "}
            {low.length
              ? "Bass MIDI " + low.map((n) => n.pitch).join(", ")
              : "Chưa có bass"}{" "}
            ·{" "}
            {low
              .flatMap((n) =>
                kick
                  .filter(
                    (k) =>
                      k.tick < n.tick + n.length && n.tick < k.tick + k.length,
                  )
                  .map((k) => "chồng kick ở xung " + k.tick),
              )
              .join(" / ") || "Chưa thấy chồng trong ô"}
          </output>
          {m.bassMode === "Bám gốc" && triadRoot(m, harmony) === undefined && (
            <p>Chưa có khối ba rõ ở đầu ô. Giữ bass đã viết hoặc chọn một bậc nền rồi nghe lại.</p>
          )}
          <small>So độ dài sự kiện, chưa đo che lấp. 480 xung mỗi phách.</small>
        </>
      )}
      {stage === 3 && (
        <>
          <div className="fd-row">
            {num("sourceBar", "Mô-típ từ ô", 1, 13)}
            {toggle("motif", "Nhắc hai ô tiếp")}
            {num("delayNote", "Dời câu đáp · xung", 0, 120)}
            {num("transpose", "Đổi cao độ · bán âm", -5, 5)}
            {toggle("alternate", "Đổi nền ô chẵn")}
          </div>
          <output>
            Ô {i + 1} ·{" "}
            {line
              .map((n) => {
                const now = harmony.filter(
                  (c) => c.tick <= n.tick && c.tick + c.length > n.tick,
                );
                return (
                  n.pitch +
                  " · " +
                  (!now.length
                    ? "cần nền"
                    : now.some((c) => c.pitch % 12 === n.pitch % 12)
                      ? "thuộc khối"
                      : "ngoài khối, nghe đích")
                );
              })
              .join(" / ") || "Chưa có câu dẫn"}
          </output>
          <small>
            Nốt nền trước → nay ·{" "}
            {i
              ? events(m, i - 1)
                  .filter((n) => n.layer === "Nền")
                  .map((n) => n.pitch)
                  .join(" ")
              : "—"}{" "}
            → {harmony.map((n) => n.pitch).join(" ") || "—"} · Không thay clip
            khi thử đổi nền.
          </small>
        </>
      )}
      {stage === 4 && (
        <>
          <div className="fd-answers">
            <Choice
              label="Lớp thử"
              list={["Dẫn", "Nền", "Bass"]}
              value={m.synth.role}
              change={(x) =>
                update({ synth: { ...m.synth, role: x as Track } })
              }
            />
            <Choice
              label="Dạng sóng"
              value={m.synth.wave}
              list={["Gốc", "Sin", "Răng cưa", "Vuông"]}
              change={(wave) => update({ synth: { ...m.synth, wave } })}
            />
            {(
              [
                ["attack", "Attack ms", 1, 600],
                ["decay", "Decay ms", 1, 900],
                ["sustain", "Sustain %", 0, 100],
                ["release", "Release ms", 2, 1500],
                ["cutoff", "Cutoff Hz", 60, 15000],
                ["resonance", "Cộng hưởng Q", 1, 8],
              ] as const
            ).map(([key, label, min, max]) => (
              <Numeric
                key={key}
                {...{ label, min, max }}
                value={m.synth[key]}
                change={(n) => update({ synth: { ...m.synth, [key]: n } })}
              />
            ))}
          </div>
          <button onClick={() => update({ synth: patchDefault })}>
            Đặt lại tiếng
          </button>
          <p>
            {m.synth.wave === "Gốc"
              ? "Chọn sóng để bật bộ tổng hợp web."
              : m.synth.attack > 100
                ? "Nghe đầu nốt so với kick."
                : m.synth.release > 600
                  ? "Thử rút đuôi rồi kiểm nốt sau."
                  : "So một biến trên cùng cao độ."}{" "}
            Đây là thiết lập web, không phải preset FL.
          </p>
        </>
      )}
      {stage >= 1 && stage <= 3 && (
        <>
          <div className="fd-row">
            <Numeric
              label="Bậc nền · 0 nghỉ"
              min={0}
              max={7}
              value={b.harmony}
              change={(harmony) => modify({ harmony })}
            />
            <Numeric
              label="Đảo"
              min={0}
              max={2}
              value={b.inversion ?? 0}
              change={(inversion) => modify({ inversion })}
            />
            <button
              disabled={i === 15}
              onClick={() => {
                adjust({
                  bars: d.bars.map((x, j) =>
                    j === i + 1 ? structuredClone(b) : x,
                  ),
                });
                seek(i + 2);
              }}
            >
              Chép sang ô kế
            </button>
          </div>
          <div className="fd-answers">
            {(["bass", "melody"] as const).map((k) => (
              <div key={k}>
                <b>{k === "bass" ? "Bass" : "Giai điệu"} · bậc</b>
                <div className="fd-row">
                  {b[k].map((v, j) => (
                    <Numeric
                      key={j}
                      label={"Phách " + (j + 1)}
                      min={0}
                      max={7}
                      value={v}
                      change={(n) =>
                        modify({ [k]: b[k].map((x, t) => (t === j ? n : x)) })
                      }
                    />
                  ))}
                </div>
              </div>
            ))}
          </div>
        </>
      )}
      {stage === 5 && (
        <>
          <output>
            {bars(m)} ô · {lengthOf(m).toFixed(2)} s ·{" "}
            {lengthOf(m) >= 60 && lengthOf(m) <= 90
              ? "Đủ độ dài demo"
              : "Kiểm thời lượng theo yêu cầu"}
          </output>
          <p>
            {repeated.length
              ? "Trùng đoạn nguồn và lớp ở " + repeated.join(", ")
              : "Kiểm lớp ở đầu mỗi phần."}{" "}
            So thêm lớp ở đích với rút lớp trước đích.
          </p>
          {m.sections.map((s, i) => (
            <div className="prod-map" key={i}>
              <label>
                Tên đoạn
                <input
                  maxLength={36}
                  value={s.name}
                  onChange={(e) => section(i, { name: e.target.value })}
                />
              </label>
              <Numeric
                label="Từ ô"
                min={1}
                max={16}
                value={s.from}
                change={(from) => section(i, { from })}
              />
              <Numeric
                label="Số ô"
                min={1}
                max={64}
                value={s.bars}
                change={(bars) => section(i, { bars })}
              />
              <Choice
                label="Lớp"
                value={
                  {
                    full: "Đủ",
                    thin: "Bớt lớp",
                    break: "Nghỉ",
                    lift: "Thêm hat",
                  }[s.shape]
                }
                list={["Đủ", "Bớt lớp", "Nghỉ", "Thêm hat"]}
                change={(v) =>
                  section(i, {
                    shape: (["full", "thin", "break", "lift"] as const)[
                      ["Đủ", "Bớt lớp", "Nghỉ", "Thêm hat"].indexOf(v)
                    ],
                  })
                }
              />
              <button
                disabled={m.sections.length <= 1}
                onClick={() =>
                  update({ sections: m.sections.filter((_, n) => n !== i) })
                }
              >
                Bỏ đoạn
              </button>
            </div>
          ))}
          <button
            disabled={m.sections.length >= 12}
            onClick={() =>
              update({
                sections: [
                  ...m.sections,
                  { name: "Đoạn mới", bars: 8, from: 1, shape: "full" },
                ],
              })
            }
          >
            Thêm đoạn
          </button>
          <small>
            Đọc từ ô nguồn rồi quay vòng 16 ô. Tổng {rows.length} ô. Giới hạn
            xuất 5 phút.
          </small>
        </>
      )}
      {stage === 6 && (
        <>
          <div className="fd-row">
            {["Lớp dẫn quá lớn", "Bass kéo dài", "Vang lấn đuôi"].map(
              (x, j) => (
                <button
                  key={x}
                  onClick={() => {
                    update(
                      j === 0
                        ? { gain: m.gain.map((g, i) => (i === 5 ? 9 : g)) }
                        : j === 1
                          ? { bassLength: 1320 }
                          : { echo: 82 },
                      true,
                    );
                  }}
                >
                  {x}
                </button>
              ),
            )}
            {toggle("mono", "Mono")}
            {num("echo", "Vang dẫn %", 0, 85)}
          </div>
          <small>
            Thử lỗi trên lớp có sẵn. Giữ tình huống làm A, dự đoán rồi sửa một
            biến. Rút bass ở mục Bass.
          </small>
          {tracks.map((x, j) => (
            <div key={x} className="fd-row">
              <b>{x}</b>
              {(["gain", "pan"] as const).map((k) => (
                <Numeric
                  key={k}
                  label={k === "gain" ? "Mức dB" : "Pan %"}
                  min={k === "gain" ? -60 : -100}
                  max={k === "gain" ? 12 : 100}
                  value={m[k][j]}
                  change={(n) =>
                    update({ [k]: m[k].map((v, i) => (i === j ? n : v)) })
                  }
                />
              ))}
            </div>
          ))}
          <Link to="/studio">Soi phổ và EQ trong Studio</Link>
        </>
      )}
    </>
  );
}
