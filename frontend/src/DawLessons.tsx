import { useState } from "react";
import {
  eventsFor,
  sound,
  controlPlan,
  audioOnly,
  validate,
  type Assignment,
  type Source,
} from "./dawExchange";
import type { Panel } from "./DawReturn";
import { mixdown } from "./productionAudio";
import { Numeric } from "./ProductionControls";
import { saveBlob } from "./song";
import { sourcePcmWave } from "./pcm10";

export const sessions = [
  [
    "Mở đúng đoạn",
    "Tìm tiếng bass đầu tiên và chỗ nó dứt.",
    "So WAV với Pattern trên Playlist. Đếm từ đầu vùng, kể cả im lặng.",
    "Thử bốn ô khác có khoảng nghỉ đầu.",
    "Nghe lệch dần? Kiểm BPM. Lệch đều? Kiểm điểm thả Pattern.",
    "Chỉ đếm tiếng bass, rồi đếm cả nghỉ.",
  ],
  [
    "Groove",
    "Cú nào làm nhịp bị kéo về sau?",
    "Trên Piano roll giữ kick chính. Đổi velocity một cú phụ rồi dịch cú tiếp theo. Nghe lại chậm hơn.",
    "Thử hai cú khác trên nhịp mới.",
    "Đừng kéo cả Pattern khi chỉ muốn thay một cú.",
    "Giữ một cú làm mốc và gõ tay cùng nó.",
  ],
  [
    "Kick và bass",
    "Câu cuối có chỗ thở trước điểm chuyển không?",
    "Chọn ô 7–10. Thu đuôi bass cuối ô 8. Nghe riêng rồi cùng kick, kiểm ô 3–4.",
    "Tìm một điểm chuyển khác, thử giữ đuôi dài.",
    "Đừng kéo đầu nốt khi chỉ muốn rút đuôi.",
    "Nếu bị hụt lực, trả nửa phần vừa rút.",
  ],
  [
    "Hòa âm và câu hát",
    "Bè nào chen vào câu dẫn?",
    "Giữ giai điệu và bass. Dời nốt thấp của hợp âm lên một quãng tám. So nốt chung.",
    "Đổi một thế đảo khác ở câu mới.",
    "Dời cả hợp âm sẽ làm mất phép so từng bè.",
    "Nghe riêng bè vừa dời, rồi nghe với câu dẫn.",
  ],
  [
    "Bố cục và mix",
    "Điểm vào ô 9 đã rõ hơn chưa?",
    "Trên Playlist thử chừa nghỉ trước điểm vào. So cả đoạn sửa và đoạn đối chứng.",
    "Thử bỏ một lớp ở phần mở thay vì thêm lớp.",
    "Đừng thay mức tổng để làm đoạn mới có vẻ hay hơn.",
    "Chỉ giữ sửa nếu câu trước vẫn trọn ý.",
  ],
  [
    "Xuất và bàn giao",
    "Bản mở lại còn đủ đầu và đuôi không?",
    "Chọn vùng trên Playlist trong Song mode, xuất WAV. Kiểm Tail và đường Mixer nếu tách lớp. Nhập lại vào project trống.",
    "Giao một đoạn khác có đuôi vang và ghi rõ giới hạn.",
    "Kiểm gốc thời gian từng lớp trước khi ghép.",
    "So tiếng đầu và độ tắt cuối với bản tham chiếu.",
  ],
];
export function rehearsal(
  src: Source,
  p: Assignment,
  amount: number,
  tempo: number,
) {
  const d = src.d,
    notes = eventsFor(d, { ...p, layer: "Tất cả" });
  const target = (p.last - p.first >= 1 ? 2 : 1) * 1920;
  const delta: string[] = [];
  const at = (n: (typeof notes)[number]) =>
    "ô " +
    (p.first + Math.floor(n.tick / 1920)) +
    " phách " +
    (1 + (n.tick % 1920) / 480).toFixed(3);
  if (p.lesson === 2) {
    const drums = notes
      .filter((n) => ["Kick", "HiHat", "Clap"].includes(n.layer))
      .sort((a, b) => a.tick - b.tick);
    const n = drums[1],
      r = drums[2];
    if (!r || r.tick + amount >= (p.last - p.first + 1) * 1920)
      throw Error("Chọn đoạn có ba cú trống và chỗ trống sau cú thứ ba.");
    const v = n.velocity;
    n.velocity = v > 32 ? v - 20 : v + 20;
    delta.push(
      n.layer + " " + at(n) + " · velocity " + v + " → " + n.velocity,
      r.layer + " " + at(r) + " · trễ " + amount + "/480 phách",
    );
    r.tick += amount;
  }
  if (p.lesson === 3) {
    const n = notes
      .filter(
        (n) => n.layer === "Bass" && n.tick < target && n.tick >= target - 1920,
      )
      .sort((x, y) => y.tick - x.tick)[0];
    if (!n || n.length <= amount)
      throw Error("Chọn vùng có bass ở ô thứ hai hoặc giảm số tick.");
    delta.push(
      at(n) + " · Bass " + n.length + " → " + (n.length - amount) + " tick",
    );
    n.length -= amount;
  }
  if (p.lesson === 4) {
    const bed = notes.filter((n) => n.layer === "Nền");
    const chord = bed
      .filter((n) => n.tick === bed[0]?.tick)
      .sort((x, y) => x.pitch - y.pitch);
    const n = chord[0];
    if (chord.length < 2 || n.pitch > 115)
      throw Error("Cần một hợp âm có nhiều bè để đảo.");
    delta.push(
      at(n) +
        " · " +
        n.pitch +
        " → " +
        (n.pitch + 12) +
        " · giữ " +
        chord
          .slice(1)
          .map((x) => x.pitch)
          .join(", ") +
        " · giữ nguyên " +
        notes.filter((n) => n.layer === "Bass").length +
        " nốt bass",
    );
    n.pitch += 12;
  }
  if (p.lesson === 5) {
    const n = notes
      .filter((n) => n.tick < target && n.layer !== "Dẫn")
      .sort((x, y) => y.tick + y.length - x.tick - x.length)[0];
    if (!n) throw Error("Chọn đoạn có nhạc đệm.");
    delta.push("Nghỉ " + n.layer + " " + at(n));
    notes.splice(notes.indexOf(n), 1);
  }
  const mix = { ...d.mix, piece: { ...d.mix.piece, bpm: tempo } };
  return {
    delta,
    render: (solo = "Tất cả", before = false) =>
      mixdown(
        mix,
        0,
        p.last - p.first + 1,
        solo,
        false,
        d.rate,
        before ? eventsFor(d, { ...p, layer: "Tất cả" }) : notes,
      ),
  };
}

export function DawLessons({
  src,
  e,
  save,
  perform,
  play,
  change,
  busy,
}: Panel & { src: Source; change: (p: Partial<Assignment>) => void }) {
  const p = e.plan,
    l = p.lesson,
    lesson = sessions[l - 1];
  const [reason, write] = useState(e.kind === "web" ? (e.reason ?? "") : ""),
    [choice, pick] = useState(e.kind === "web" ? (e.decision ?? "") : "");
  const [amount, ticks] = useState(e.amount ?? 60),
    [tempo, bpm] = useState(e.tempo ?? p.bpm);
  const [observed, report] = useState<string[]>([]);
  const [heard, mark] = useState({ before: false, after: false });
  const reset = () => {
    report([]);
    mark({ before: false, after: false });
  };
  const [file, select] = useState<File>();
  const external = audioOnly(src.d);
  const listen = (before: boolean, solo = "Tất cả", download = false) =>
    perform(async () => {
      validate(src.d, p);
      const trial = external ? null : rehearsal(src, p, amount, tempo);
      const audio = trial ? trial.render(solo, before) : await sound(src.d, p);
      const text = trial?.delta ?? [];
      const duration = audio.channels[0].length / audio.rate;
      return () => {
        report([
          ...(before ? ["Bản gốc"] : text),
          duration.toFixed(3) + " s · " + audio.rate + " Hz · " + solo,
        ]);
        if (!download) mark({ ...heard, [before ? "before" : "after"]: true });
        if (download)
          saveBlob(
            new Blob([sourcePcmWave(audio.channels, audio.rate, 24)]),
            "kiem-tra.wav",
          );
        else
          play(audio, (before ? "Gốc" : "Thử") + " · " + solo, {
            repeat: true,
          });
      };
    });
  const [check, verify] = useState("");
  return (
    <details open={e.kind === "web" && !e.job && !e.drill && !e.stemSettings}>
      <summary>Làm trên web · buổi {l}</summary>
      <p>{lesson[1]} Dùng lớp dẫn thay giọng. Chưa kiểm vocal thật.</p>
      <label>
        Dự đoán trước khi nghe
        <input
          maxLength={280}
          value={p.prediction}
          onChange={(ev) => change({ prediction: ev.target.value })}
        />
      </label>
      {external ? (
        <p>
          Nguồn stereo. Nghe bản gốc, chỉnh ở Sản xuất rồi chọn bản mới. Không
          chấm nốt riêng.
        </p>
      ) : (
        <>
          {l === 2 && (
            <Numeric
              label="BPM thử"
              value={tempo}
              min={40}
              max={240}
              change={(v) => {
                bpm(v);
                reset();
              }}
            />
          )}
          {[2, 3].includes(l) && (
            <Numeric
              label={l === 2 ? "Trễ (tick)" : "Rút (tick)"}
              value={amount}
              min={1}
              max={240}
              change={(v) => {
                ticks(v);
                reset();
              }}
            />
          )}
        </>
      )}
      <div className="fd-row">
        <button onClick={() => listen(true)}>Nghe ví dụ gốc</button>
        {!external && l > 1 && l < 6 && (
          <button onClick={() => listen(false)}>Thử thay đổi</button>
        )}
        {!external && l === 3 && (
          <>
            <button onClick={() => listen(false, "Bass")}>Bass riêng</button>
            <button onClick={() => listen(false, "Kick + bass")}>
              Ghép kick
            </button>
          </>
        )}
        <button
          onClick={() =>
            perform(async () => {
              const audio = await sound(
                src.d,
                controlPlan({ ...p, layer: "Tất cả" }),
              );
              return () => play(audio, "Đối chứng giữ nguyên");
            })
          }
        >
          Kiểm vùng giữ nguyên
        </button>
      </div>
      {l === 6 && (
        <>
          <button onClick={() => listen(true, "Tất cả", true)}>
            Xuất WAV để mở lại
          </button>
          <label>
            Mở bản kiểm
            <input
              type="file"
              accept=".wav"
              onChange={(ev) => {
                select(ev.target.files?.[0]);
                verify("");
              }}
            />
          </label>
          {file && (
            <button
              onClick={() =>
                perform(async () => {
                  const { readMedia } = await import("./productionMedia");
                  const { audio, proof } = await readMedia(file);
                  return () => {
                    verify(proof.digest + " · " + proof.seconds + " s");
                    play(audio, "WAV kiểm");
                  };
                })
              }
            >
              Kiểm tệp và nghe
            </button>
          )}
          <small>{check}</small>
        </>
      )}
      <small>
        {observed.join(" · ") ||
          (!e.job && !e.drill && e.kind === "web" ? e.delta?.join(" · ") : "")}
      </small>
      {!external && l >= 2 && l <= 5 && (
        <small>Nghe cả ví dụ gốc và một thay đổi trước khi lưu.</small>
      )}
      <p>{lesson[4]}</p>
      <button disabled={p.help} onClick={() => change({ help: true })}>
        Xin gợi ý
      </button>
      {p.help && <p>{lesson[5]}</p>}
      <p>Tự thử · {lesson[3]}</p>
      <label>
        Cách luyện tự khai
        <select
          disabled={p.help}
          value={p.help ? "Có hướng dẫn" : (p.mode ?? "")}
          onChange={(ev) => change({ mode: ev.target.value })}
        >
          <option value="">Chưa khai</option>
          {["Có hướng dẫn", "Tự làm", "Vận dụng trên dự án mới", "Ôn lại"].map(
            (t) => (
              <option key={t}>{t}</option>
            ),
          )}
        </select>
      </label>
      <label>
        Quyết định trên web
        <select value={choice} onChange={(ev) => pick(ev.target.value)}>
          <option value="">Chọn sau khi nghe</option>
          {["Giữ gốc", "Giữ thay đổi", "Thử lại"].map((x) => (
            <option key={x}>{x}</option>
          ))}
        </select>
      </label>
      <label>
        {l === 1 ? "Mốc đầu, cuối và cách kiểm" : "Lý do và giới hạn"}
        <input
          maxLength={500}
          value={reason}
          onChange={(ev) => write(ev.target.value)}
        />
      </label>
      <button
        disabled={
          busy ||
          !p.prediction.trim() ||
          !observed.length ||
          !heard.before ||
          (!external && l >= 2 && l <= 5 && !heard.after) ||
          !reason.trim() ||
          !choice ||
          (l === 6 && !check)
        }
        onClick={() => {
          void save({
            id: crypto.randomUUID(),
            kind: "web",
            plan: p,
            reason,
            decision: choice,
            amount,
            tempo,
            delta: [
              ...(heard.after && observed[0] === "Bản gốc"
                ? rehearsal(src, p, amount, tempo).delta
                : []),
              ...observed,
              check,
            ].filter(Boolean),
          });
        }}
      >
        Lưu bài trên web
      </button>
    </details>
  );
}
