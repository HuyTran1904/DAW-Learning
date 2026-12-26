import { useMemo, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { comparison, type Demo } from "./comparison10";
import { kits, padNames } from "./drums10";
import { keyboards, basses } from "./voices10";
import { patches, shapes, type Shape, type Patch } from "./synth10";
import { wave24 } from "./pcm10";
import { saveBlob } from "./song";
import { SyncedPlayer } from "./SyncedPlayer";
import "./sound10.css";
const names = {
  Trống: padNames,
  Phím: Object.keys(keyboards),
  Bass: Object.keys(basses),
  Synth: Object.keys(patches),
};
const steps: Record<Demo["group"], string> = {
  Trống:
    "Chú ý cú chạm đầu và đuôi vang. Trong Channel Rack, đổi riêng sample, giữ nguyên bước và lực gõ.",
  Phím: "Nghe thời gian từ lúc gõ đến khi âm nhỏ dần. Trong Piano roll, giữ một nốt rồi thay tiếng đàn và so lại.",
  Bass: "Nghe phần trầm trên tai nghe rồi kiểm lại trên loa nhỏ. Trong Piano roll, dùng cùng nốt thấp và đổi riêng nhạc cụ.",
  Synth:
    "Chú ý độ sáng khi âm mở ra. Trong synth, hạ cutoff của bộ lọc thông thấp rồi nghe lại cùng nốt.",
};
const limits: Record<
  Exclude<keyof Patch, "shape">,
  [number, number, number]
> = {
  attack: [0.001, 0.65, 0.001],
  decay: [0.01, 1, 0.01],
  sustain: [0, 1, 0.01],
  release: [0.01, 0.8, 0.01],
  cutoff: [120, 16000, 10],
  resonance: [0.4, 6, 0.1],
  lfo: [0, 12, 0.1],
  depth: [0, 1, 0.01],
  width: [0, 1, 0.01],
  detune: [0, 25, 1],
};
function report(config: Demo) {
  return (
    <details>
      <summary>Ghi phiếu nghe cá nhân</summary>
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const values = Object.fromEntries(new FormData(e.currentTarget));
          saveBlob(
            new Blob([JSON.stringify({ config, values }, null, 2)], {
              type: "application/json",
            }),
            "phieu-nghe.json",
          );
        }}
      >
        <p>
          Đánh giá bản B từ 1 đến 5, 5 là tốt nhất. Để trống mục chưa thử. Phiếu
          chỉ tải về máy.
        </p>
        <div className="transport10">
          {[
            "Độ tự nhiên",
            "Độ rõ",
            "Độ động",
            "Âm sắc",
            "Đầu âm",
            "Nhạc tính",
            "Không gian",
            "Giá trị học",
            "Nghe lâu dễ chịu",
          ].map((s) => (
            <label key={s}>
              {s}{" "}
              <select name={s}>
                <option value="">—</option>
                {[1, 2, 3, 4, 5].map((n) => (
                  <option key={n}>{n}</option>
                ))}
              </select>
            </label>
          ))}
        </div>
        <label>
          Thiết bị, mức nghe và điểm cần sửa
          <textarea name="notes" required />
        </label>
        <button>Tải phiếu</button>
      </form>
    </details>
  );
}
export default function SoundLab() {
  const [params] = useSearchParams();
  const [d, select] = useState<Demo>(() => {
    const name = params.get("instrument") ?? "";
    const group = (Object.keys(names) as Demo["group"][]).find((g) =>
      names[g].includes(name),
    );
    return {
      group: group ?? "Trống",
      name: group ? name : "Kick",
      kit: "Pop",
      pitch: group === "Bass" ? 36 : 60,
      velocity: 100,
      pedal: false,
      enhance: false,
      glide: 0,
      patch: group === "Synth" ? patches[name] : patches.Lead,
    };
  });
  const update = (change: Partial<Demo>) => select({ ...d, ...change });
  const pair = useMemo(() => comparison(d), [d]);
  const group = d.group;
  const reset = JSON.stringify(d);
  return (
    <div className="lab10">
      <Link to="/studio">← Studio</Link>
      <h1>Phòng nghe nhạc cụ</h1>
      <div className="grid10">
        <section className="source10">
          <h2>Chọn chất âm</h2>
          <div className="transport10">
            {(Object.keys(names) as Demo["group"][]).map((g) => (
              <button
                key={g}
                aria-pressed={g === group}
                onClick={() => {
                  const name = names[g][0];
                  update({
                    group: g,
                    name,
                    pitch: g === "Bass" ? 36 : 60,
                    patch: patches[name] ?? patches.Lead,
                  });
                }}
              >
                {g}
              </button>
            ))}
          </div>
          {group === "Trống" && (
            <label>
              Bộ trống
              <select
                value={d.kit}
                onChange={(e) => update({ kit: e.target.value })}
              >
                {Object.keys(kits).map((n) => (
                  <option key={n}>{n}</option>
                ))}
              </select>
            </label>
          )}
          <label>
            Nhạc cụ
            <select
              value={d.name}
              onChange={(e) =>
                update({
                  name: e.target.value,
                  patch: patches[e.target.value] ?? d.patch,
                })
              }
            >
              {names[group].map((n) => (
                <option key={n}>{n}</option>
              ))}
            </select>
          </label>
          {group !== "Trống" && (
            <label>
              Nốt MIDI · {d.pitch}
              <input
                type="range"
                min={group === "Bass" ? 24 : 40}
                max={group === "Bass" ? 55 : 84}
                value={d.pitch}
                onChange={(e) => update({ pitch: +e.target.value })}
              />
            </label>
          )}
          {group !== "Synth" && (
            <label>
              Lực gõ {group === "Trống" ? "B" : ""} · {d.velocity}
              <input
                type="range"
                min={20}
                max={127}
                value={d.velocity}
                onChange={(e) => update({ velocity: +e.target.value })}
              />
            </label>
          )}
          {group === "Phím" && (
            <label>
              Giữ vang B
              <input
                type="checkbox"
                checked={d.pedal}
                onChange={(e) => update({ pedal: e.target.checked })}
              />
            </label>
          )}
          {group === "Bass" && (
            <>
              <label>
                Thêm hài B cho loa nhỏ
                <input
                  type="checkbox"
                  checked={d.enhance}
                  onChange={(e) => update({ enhance: e.target.checked })}
                />
              </label>
              <label>
                Trượt B · {Math.round(d.glide * 1000)} ms
                <input
                  type="range"
                  min={0}
                  max={0.3}
                  step={0.01}
                  value={d.glide}
                  onChange={(e) => update({ glide: +e.target.value })}
                />
              </label>
            </>
          )}
          {group === "Synth" && (
            <details>
              <summary>Chỉnh âm B</summary>
              <label>
                Sóng
                <select
                  value={d.patch.shape}
                  onChange={(e) =>
                    update({
                      patch: { ...d.patch, shape: e.target.value as Shape },
                    })
                  }
                >
                  {shapes.map((n) => (
                    <option key={n}>{n}</option>
                  ))}
                </select>
              </label>
              {(Object.keys(limits) as (keyof typeof limits)[]).map((k) => (
                <label key={k}>
                  {k} · {d.patch[k]}
                  <input
                    type="range"
                    min={limits[k][0]}
                    max={limits[k][1]}
                    step={limits[k][2]}
                    value={d.patch[k]}
                    onChange={(e) =>
                      update({ patch: { ...d.patch, [k]: +e.target.value } })
                    }
                  />
                </label>
              ))}
              <button onClick={() => update({ patch: patches[d.name] })}>
                Khôi phục âm gốc
              </button>
            </details>
          )}
          <p>
            A · {group === "Synth" ? "Sóng sin tham chiếu" : "Tiếng cũ 9.1"}
            <br />B · {d.name} mô phỏng 10.0
          </p>
          <p>{steps[group]}</p>
          <button
            onClick={() =>
              saveBlob(
                new Blob([wave24(pair[1].channels, 48000)], {
                  type: "audio/wav",
                }),
                "B.wav",
              )
            }
          >
            Tải B · WAV 48 kHz / 24 bit
          </button>
        </section>
        <SyncedPlayer key={reset} pair={pair} explain={steps[group]} />
      </div>
      <p>
        Bắt đầu với âm lượng nhỏ. Hai bản cùng mốc 2 giây. Cân RMS chỉ giảm bản
        mạnh hơn và không đảm bảo nghe to bằng nhau. Tắt khi so lực gõ. Đổi nhạc
        cụ sẽ bắt đầu lượt mới.
      </p>
      <div key={reset}>{report(d)}</div>
    </div>
  );
}
