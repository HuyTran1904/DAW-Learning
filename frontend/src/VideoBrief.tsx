import { useState } from "react";
import { Numeric, Choice } from "./ProductionControls";
import {
  bounce,
  sourceDuration,
  measure,
  duration,
  type ProductionData,
} from "./productionDelivery";
import {
  standard,
  videoZip,
  videoPair,
  checkVideo,
  specs,
  type Brief,
} from "./videoDelivery";
import { snapshot, unresolved } from "./productionReview";
import type { PageRow } from "./models";
import type { AudioPair } from "./productionAudio";
import { saveBlob } from "./song";
import { mediaKey } from "./productionMedia";

type Props = {
  d: ProductionData;
  rows: PageRow[];
  change: (p: Partial<ProductionData>) => void;
  save: (x: ProductionData) => Promise<boolean>;
  perform: (t: () => Promise<() => void>) => void;
  play: (
    a: AudioPair,
    title: string,
    from?: number,
    seconds?: number,
    repeat?: boolean,
  ) => void;
  stop: () => void;
};
export function VideoBrief({
  d,
  rows,
  change,
  save,
  perform,
  play,
  stop,
}: Props) {
  const t = d.text;
  const [preview, previewed] = useState(""),
    [notice, say] = useState(""),
    [approval, approve] = useState("");
  const b = { ...standard };
  for (const k of Object.keys(standard) as (keyof Brief)[]) {
    const n = Number(t["video-" + k]);
    if (Number.isFinite(n) && n >= 0 && n <= 48000) b[k] = n;
  }
  const fields = (patch: Record<string, string>) => {
    stop();
    if (!Object.keys(patch).some((k) => k.startsWith("video-verified")))
      say("");
    change({ text: { ...t, ...patch } });
  };
  const set = (k: string, v: string | number) =>
    fields({ ["video-" + k]: String(v) });
  const num = (
    label: string,
    k: string,
    def: number,
    min = 0,
    max = 300,
    step = 0.01,
  ) => (
    <Numeric
      label={label}
      value={Number(t["video-" + k] ?? def)}
      min={min}
      max={max}
      step={step}
      change={(x) => set(k, x)}
    />
  );
  const input = (k: string, title: string) => (
    <label>
      {title}
      <input
        maxLength={320}
        value={t["video-" + k] ?? ""}
        onChange={(e) => set(k, e.target.value)}
      />
    </label>
  );
  const short = t["video-role"] === "Bản ngắn",
    target = short ? b.short : b.long;
  const source = sourceDuration(d);
  const from = Number(t["video-from"] ?? 0),
    voice = Number(t["video-voice"] ?? Math.round(target * 0.4));
  const cut = {
    from,
    seconds: target,
    voice,
    duck: Number(t["video-duck"] ?? 0),
    fade: Number(t["video-fade"] ?? 0),
  };
  const next: ProductionData = {
    ...d,
    cut,
    unit: "Giây",
    marks: [voice, Math.max(0, target - 2)],
    check: undefined,
    capture: undefined,
    rate: d.external ? d.rate : b.rate === 48000 ? 48000 : 44100,
    bits: d.external ? d.bits : b.bits === 24 ? 24 : 16,
    projectId: d.projectId ?? crypto.randomUUID(),
    text: {
      ...t,
      version: (short ? "Ngắn" : "Chính") + " · " + target + " s",
      recheck: "yes",
      origin: "",
      quietOK: "",
    },
  };
  const key = JSON.stringify([cut, d.external, d.mix, next.rate, next.bits]);
  const diff = source - from - target;
  const times = [from, from + voice, from + Math.max(0, target - 2)];
  const versions = [Number(t["video-main"] || 0), Number(t["video-mini"] || 0)];
  const notes = [t["video-mainNote"] || "", t["video-miniNote"] || ""];
  const pair =
    versions.every((i) => !!rows[i - 1]) && versions[0] !== versions[1]
      ? versions.map((i) => snapshot(rows, i))
      : [];
  const open = versions.reduce((n, v) => n + unresolved(d.feedback, v), 0);
  const signature = JSON.stringify([versions, notes, b, open]);
  function choose(i: number) {
    const k = i ? "mini" : "main",
      title = i ? "ngắn" : "chính";
    return (
      <div key={k}>
        <label>
          Bản {title} để giao
          <select
            value={versions[i]}
            onChange={(e) =>
              fields({
                ["video-" + k]: e.target.value,
                ["video-" + k + "Note"]: "",
              })
            }
          >
            <option value={0}>Chọn phiên bản</option>
            {rows.map((r) => (
              <option key={r.revision} value={r.revision}>
                Bản {r.revision} ·{" "}
                {duration(snapshot(rows, r.revision)).toFixed(3)} s
              </option>
            ))}
          </select>
        </label>
        {input(k + "Note", "Ghi chú giao bản " + title)}
      </div>
    );
  }
  const issues = pair.flatMap((p, i) =>
    p.check
      ? specs(
          p.check.proof,
          Math.round(p.check.proof.rate * p.check.proof.seconds),
          p.check.duplicate,
          i ? b.short : b.long,
          b,
        ).map((x) => "Bản " + versions[i] + " · " + x)
      : ["Bản " + versions[i] + " chưa đo."],
  );
  const sourceSaved = rows.some((r) => {
    const x = JSON.parse(r.payload);
    return (
      !x.cut &&
      JSON.stringify([d.mix, d.external]) ===
        JSON.stringify([x.mix, x.external])
    );
  });
  return (
    <details className="video-brief">
      <summary>
        Nhạc cho video · {b.long} s và {b.short} s
      </summary>
      <p>
        Brief mô phỏng · Vào ý chính ngay, chừa khoảng cho lời đọc rồi kết rõ.
        Sau góp ý, làm thoáng phần giữa mà vẫn giữ câu kết.
      </p>
      <small>
        Chưa kiểm với giọng thật. Thời lượng và định dạng không đánh giá ý nhạc.
      </small>
      <details>
        <summary>
          Yêu cầu WAV PCM · {b.rate} Hz · {b.bits} bit · {b.channels} kênh · ±
          {b.tolerance} ms
        </summary>
        <div className="fd-row">
          {num("Bản chính (s)", "long", 30, 5, 150)}
          {num("Bản ngắn (s)", "short", 15, 4, 120)}
          {num("Dung sai (ms)", "tolerance", 50, 0, 500, 1)}
          <Choice
            label="Tần số (Hz)"
            value={String(b.rate)}
            list={["48000", "44100"]}
            change={(x) => set("rate", x)}
          />
          <Choice
            label="Độ sâu (bit)"
            value={String(b.bits)}
            list={["24", "16"]}
            change={(x) => set("bits", x)}
          />
          <Choice
            label="Số kênh"
            value={String(b.channels)}
            list={["2", "1"]}
            change={(x) => set("channels", x)}
          />
        </div>
        <p>
          WAV riêng giữ tần số nguồn. Web ghi PCM 16 hoặc 24 bit. Nếu cần đổi,
          xuất lại từ DAW rồi chọn Dùng WAV riêng.
        </p>
        <div className="fd-answers">
          {input("ask", "Điều cần hỏi về lời đọc")}
          {input("rights", "Nguồn và quyền được dùng")}
        </div>
      </details>
      <h3>1 · Chọn câu trên nguồn {source.toFixed(3)} s</h3>
      {!sourceSaved && (
        <p>
          Lưu phiên bản đầu vào trước khi cắt. Dùng WAV riêng, xuất từ Demo hoặc
          dựng các phần ở Bố cục.
        </p>
      )}
      {!d.external && (
        <output>
          4/4 · {d.mix.piece.bpm} BPM · 12 ô ={" "}
          {(2880 / d.mix.piece.bpm).toFixed(2)} s · 6 ô ={" "}
          {(1440 / d.mix.piece.bpm).toFixed(2)} s
        </output>
      )}
      <div className="fd-row">
        <Choice
          label="Vai trò đoạn"
          list={["Bản chính", "Bản ngắn"]}
          value={short ? "Bản ngắn" : "Bản chính"}
          change={(x) =>
            fields({
              "video-role": x,
              "video-voice": String(
                Math.round((x === "Bản ngắn" ? b.short : b.long) * 0.4),
              ),
            })
          }
        />
        {num("Nhận diện từ (s)", "from", 0)}
        {num(
          "Lời vào sau (s)",
          "voice",
          Math.round(target * 0.4),
          0,
          target - 3,
        )}
        {num("Nền dưới lời (dB)", "duck", 0, -12, 0, 0.5)}
        {num("Vuốt đuôi (s)", "fade", 0, 0, 2)}
      </div>
      <div className="fd-row">
        {times.map((s, i) => (
          <button
            key={i}
            disabled={s >= source}
            onClick={() =>
              perform(async () => {
                const a = await bounce({ ...d, cut: undefined });
                return () => play(a, "Nguồn", s, i === 2 ? 3 : 2, false);
              })
            }
          >
            {["Nhận diện", "Chỗ lời đọc", "Điểm kết"][i]} · {s.toFixed(2)} s
          </button>
        ))}
      </div>
      <p>
        {diff < 0
          ? "Thiếu " +
            (-diff).toFixed(3) +
            " s. Viết thêm câu kết hoặc lùi điểm đầu, không chèn im."
          : "Dư " +
            diff.toFixed(3) +
            " s. Nghe qua đuôi trước khi cắt. Nếu mất tiếng ngân, rút đoạn chuyển hoặc viết lại câu kết."}
      </p>
      <small>
        Mức nền chỉ đổi trong 3 giây từ chỗ lời vào. Thử −2 dB rồi so với bản
        gốc.
      </small>
      <div className="fd-row">
        <button
          disabled={diff < -0.000001 || voice + 3 > target || b.short >= b.long}
          onClick={() =>
            perform(async () => {
              const a = await bounce(next);
              return () => {
                play(
                  a,
                  "Xem trước điểm kết",
                  Math.max(0, target - 3),
                  3,
                  false,
                );
                previewed(key);
              };
            })
          }
        >
          Nghe thử đuôi cắt
        </button>
        <button
          disabled={!sourceSaved || preview !== key}
          onClick={() =>
            perform(async () => {
              const check = await measure(next);
              return () => {
                void save({ ...next, check }).then((ok) => {
                  if (ok) {
                    say(
                      "Đã lưu bản " +
                        (rows.length + 1) +
                        " · " +
                        target +
                        " s. Xuất WAV rồi nạp lại để kiểm.",
                    );
                    previewed("");
                  }
                });
              };
            })
          }
        >
          Cắt, đo và lưu riêng
        </button>
      </div>
      {b.short >= b.long && (
        <p role="alert">Bản ngắn phải ngắn hơn bản chính.</p>
      )}
      {voice + 3 > target && (
        <p role="alert">Đặt lời vào sớm hơn để còn 3 giây.</p>
      )}
      <h3>2 · So WAV với bản đang sửa</h3>
      <label className="fd-wave-file">
        Nạp lại WAV video
        <input
          type="file"
          accept=".wav"
          onChange={(e) => {
            const f = e.target.files?.[0];
            e.target.value = "";
            if (f)
              perform(async () => {
                const result = await checkVideo(f, d, target, b);
                return () => {
                  const msg =
                    result.frames +
                    " khung · " +
                    result.proof.rate +
                    " Hz · " +
                    (result.issues.join(" ") ||
                      "Trùng bản dựng và đúng thông số.");
                  say(msg);
                  if (
                    !result.issues.length &&
                    d.check &&
                    mediaKey(result.proof) === mediaKey(d.check.proof)
                  )
                    set(
                      "verified" + (short ? "S" : "L"),
                      mediaKey(result.proof),
                    );
                };
              });
          }}
        />
      </label>
      <output role="status">{notice}</output>
      <p>
        Đến Tình huống để ghi ý kiến ở chỗ lời đọc. Thử sửa, nghe lại điểm kết
        rồi chọn đúng hai bản đã lưu.
      </p>
      <div className="fd-row">
        {d.cut && (
          <button
            onClick={() =>
              perform(async () => {
                const a = await bounce(d);
                return () =>
                  play(a, "Vùng lời đọc", d.cut?.voice ?? 0, 3, false);
              })
            }
          >
            Nghe vùng lời sau cắt
          </button>
        )}
        {rows.length > 0 && (
          <button
            onClick={() => {
              stop();
              change({ step: 8 });
            }}
          >
            Ghi góp ý tại mốc
          </button>
        )}
      </div>
      <h3>3 · Chọn hai bản bàn giao</h3>
      <div className="fd-answers">{[0, 1].map(choose)}</div>
      {pair.length === 2 && (
        <>
          <button
            onClick={() =>
              perform(async () => {
                const a = await videoPair(pair);
                return () => play(a, "Chính rồi ngắn", 0, 0, false);
              })
            }
          >
            Nghe liền hai bản
          </button>
          <p>
            Chính · bản {versions[0]} → Ngắn · bản {versions[1]} · {open} lượt
            góp ý chưa xác nhận theo từng bản.
          </p>
          {issues.map((x) => (
            <p key={x}>{x}</p>
          ))}
          {pair.map((x, i) => (
            <small key={i}>
              Bản {versions[i]} ·{" "}
              {x.check &&
              t["video-verified" + (i ? "S" : "L")] === mediaKey(x.check.proof)
                ? "đã nạp lại đúng WAV"
                : "chưa xác nhận nạp lại"}{" "}
            </small>
          ))}
          <label className="prod-box">
            <input
              type="checkbox"
              checked={approval === signature}
              onChange={(e) => approve(e.target.checked ? signature : "")}
            />
            Tôi có quyền giao hai WAV và ghi chú trên
          </label>
          <button
            disabled={approval !== signature || pair.some((x) => !x.check)}
            onClick={() =>
              perform(async () => {
                const result = await videoZip(versions, pair, b, notes, open);
                return () => {
                  saveBlob(
                    result.blob,
                    result.draft ? "video-nhap.zip" : "video.zip",
                  );
                  say(
                    result.draft
                      ? "Đã xuất nháp. Xem mục còn mở trong danh mục."
                      : "Đã xuất hai bản nghe. Chưa đánh giá sáng tạo.",
                  );
                };
              })
            }
          >
            Xuất ZIP video{issues.length || open ? " nháp" : ""}
          </button>
          <details>
            <summary>
              Hồ sơ riêng · Video mô phỏng · bản {versions.join(" và ")}
            </summary>
            <div className="fd-answers">
              {input("job", "Vai trò của tôi")}
              {input("brief", "Yêu cầu nhãn hàng")}
              {input("kept", "Ý nhạc giữ ở cả hai bản")}
              {input("edit", "Sửa gì sau góp ý")}
              {input("limit", "Điều chưa kiểm")}
            </div>
            {pair.map((x, i) => (
              <div className="fd-row" key={i}>
                Bản {versions[i]}
                {[x.cut?.voice ?? 0, Math.max(0, duration(x) - 2)].map(
                  (s, j) => (
                    <button
                      key={j}
                      onClick={() =>
                        perform(async () => {
                          const a = await bounce(x);
                          return () => play(a, "Hồ sơ", s, 3, false);
                        })
                      }
                    >
                      {j ? "Kết" : "Lời"} · {s.toFixed(2)} s
                    </button>
                  ),
                )}
              </div>
            ))}
            <small>Lưu phiên bản để giữ hồ sơ trong sổ. Không công bố.</small>
          </details>
          <button
            onClick={() => {
              const text = Object.fromEntries(
                Object.entries(t).filter(([k]) => !k.startsWith("video-")),
              );
              stop();
              change({
                text: {
                  ...text,
                  "video-long": b.long === 20 ? "25" : "20",
                  "video-short": "10",
                  "video-voice": "6",
                },
              });
              previewed("");
              say("Đề mới. Tự chọn câu nhận diện và điểm kết.");
            }}
          >
            Đổi đề sau khi lưu hồ sơ
          </button>
        </>
      )}
    </details>
  );
}
