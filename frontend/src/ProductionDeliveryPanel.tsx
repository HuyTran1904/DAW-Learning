import { unresolved } from "./productionReview";
import { useState, type ReactNode } from "react";
import type { PageRow } from "./models";
import { Numeric, Choice } from "./ProductionControls";
import {
  markers,
  attachMedia,
  checkedAudio,
  measure,
  readStems,
  included,
  publicFields,
  stemNames,
  deliveryZip,
  problems,
  type ProductionData,
} from "./productionDelivery";
import { levelText } from "./region17";
import { sourceAudio } from "./productionMedia";
import type { Mix, AudioPair } from "./productionAudio";
import { saveBlob } from "./song";

export const scenarios = [
  [
    "Pop cho ca sĩ",
    "Đệm thoáng đầu bài. Dùng câu dẫn làm mốc khi chưa có vocal. Tăng tương phản ở điệp khúc.",
    "Làm rõ câu cuối đoạn đầu, giữ độ rộng khi vào điệp khúc.",
    "Đổi sang câu hát vào sớm một phách. Chỗ nào cần rút nền?",
  ],
  [
    "Rap",
    "Chừa khoảng cho lời ở tám ô. So điểm vào bass với kick và độ dày hat.",
    "Giảm mật độ đoạn lời nhưng giữ chuyển động.",
    "Đặt lại khoảng nghỉ khi chuyển sang nhịp lời thưa hơn.",
  ],
  [
    "House",
    "Giữ groove lặp. Tạo khoảng nghỉ và làm nổi đường bass khi nhịp trở lại.",
    "Làm rõ điểm trở lại mà không tăng âm lượng.",
    "Thử điểm trở lại sau một khoảng nghỉ ngắn bằng nửa.",
  ],
  [
    "Tốt nghiệp",
    "Làm bản mở màn cho một sân khấu nhỏ, có chỗ giới thiệu nghệ sĩ và điểm vào dễ nhận ra. Hỏi rõ thời lượng và bản giao.",
    "Giữ nhịp đếm cho người diễn, bớt tiếng đúng lúc giới thiệu. Đề xuất thêm một bản không trống.",
    "Đổi sang sân khấu chỉ có loa mono. Nêu điều cần kiểm lại.",
  ],
];
const rubric = [
  "Đáp ứng yêu cầu",
  "Cấu trúc",
  "Ý nhạc",
  "Tương tác lớp",
  "Tự sửa",
  "Kỹ thuật tệp",
  "Giải thích cho khách",
];
type Props = {
  d: ProductionData;
  rows: PageRow[];
  scenario: string[];
  change: (p: Partial<ProductionData>) => void;
  update: (p: Partial<Mix>) => void;
  field: (key: string, title: string) => ReactNode;
  stop: () => void;
  perform: (task: () => Promise<() => void>) => void;
  play: (a: AudioPair, label: string, start: number, length: number) => void;
};
export function Delivery({
  d,
  rows,
  scenario,
  change,
  update,
  field,
  stop,
  perform,
  play,
}: Props) {
  const t = d.text,
    c = d.check,
    p = c?.proof;
  const [accepted, confirm] = useState("");
  const put = (key: string, v: string) => change({ text: { ...t, [key]: v } });
  const box = (key: string, label: string) => (
    <label key={key} className="prod-box">
      <input
        type="checkbox"
        checked={t[key] === "yes"}
        onChange={(e) => put(key, e.target.checked ? "yes" : "")}
      />
      {label}
    </label>
  );
  const files = (title: string, multiple: boolean, fn: (f: File[]) => void) => (
    <label className="fd-wave-file">
      {title}
      <input
        type="file"
        accept=".wav"
        multiple={multiple}
        onChange={(e) => {
          const f = Array.from(e.target.files ?? []);
          if (f.length) fn(f);
          e.target.value = "";
        }}
      />
    </label>
  );
  const [linked, link] = useState("");
  const restore = (work: ProductionData) => (
    <details>
      <summary>Nối lại WAV từ máy khác</summary>
      <p>
        Chọn nguồn gốc, bản đã đo hoặc các stem đã lưu. Chỉ nhận âm thanh trùng
        số đo và nội dung đã ghi.
      </p>
      {files("Chọn WAV để nối lại", true, (f) => {
        link("");
        perform(async () => {
          await attachMedia(work, f);
          return () => link("Đã nối lại " + f.length + " tệp.");
        });
      })}
      <output>{linked}</output>
    </details>
  );
  const verify = (file?: File) =>
    perform(async () => {
      const check = await measure(d, file);
      return () =>
        change({
          check,
          text: {
            ...t,
            reloaded: file ? check.proof.digest : "",
            origin: "",
            quietOK: "",
          },
        });
    });
  const selected = rows.find((r) => r.revision === Number(t.chosen));
  const x: ProductionData | undefined =
    selected && JSON.parse(selected.payload);
  const listen = (w: NonNullable<typeof p>, label: string, from = 0, len = 0) =>
    perform(async () => {
      const a =
        x?.check?.proof === w ? await checkedAudio(x) : await sourceAudio(w);
      return () => play(a, label, from, len);
    });
  const format = (
    <details open={d.step === 7}>
      <summary>Định dạng giao · WAV PCM</summary>
      <div className="fd-row">
        <Choice
          label="Kênh"
          list={["Tùy bản", "Stereo", "Mono"]}
          value={t.width || "Tùy bản"}
          change={(v) => put("width", v)}
        />
        <Choice
          label="Tần số Hz"
          list={["44100", "48000"]}
          value={String(d.rate)}
          change={(v) => {
            stop();
            change({ rate: +v as 44100 | 48000, check: undefined });
          }}
        />
        <Choice
          label="Bit"
          list={["16", "24"]}
          value={String(d.bits ?? 24)}
          change={(v) => {
            stop();
            change({ bits: +v as 16 | 24, check: undefined });
          }}
        />
        {["min", "max"].map((k, j) => (
          <Numeric
            key={k}
            label={j ? "Tối đa s" : "Tối thiểu s"}
            min={0}
            max={300}
            value={Number(t[k] || (j ? 300 : 0))}
            change={(v) => put(k, String(v))}
          />
        ))}
      </div>
      {box("stems", "Giao cả stem (từng lớp xuất riêng)")}
      {t.stems === "yes" && (
        <div className="fd-row">{stemNames.map((n) => box(n, n))}</div>
      )}
    </details>
  );
  if (d.step === 0)
    return (
      <>
        {format}
        {d.external && restore(d)}
      </>
    );
  if (d.step === 7)
    return (
      <>
        <div className="fd-row">
          <Numeric
            label="Mức tổng dB"
            min={-24}
            max={6}
            value={d.mix.master}
            change={(master) => update({ master })}
          />
          <Numeric
            label="Bão hòa"
            min={0}
            max={30}
            value={d.mix.drive}
            change={(drive) => update({ drive })}
          />
          <button onClick={() => update({ master: 0, drive: 0 })}>
            Bỏ xử lý tổng
          </button>
        </div>
        <small>
          Giữ A trước khi chỉnh. Nghe bù mức gần đúng theo RMS. Web hạ toàn bản
          nếu đỉnh xử lý vượt 0,95.
        </small>
        {format}
        <div className="fd-row">
          <button onClick={() => verify()}>Kết xuất và đo lại</button>
          {files("Đối chiếu WAV", false, (f) => verify(f[0]))}
        </div>
        {p && c && (
          <>
            <output>
              Đã đọc WAV · {p.seconds.toFixed(2)} s · {p.channels} kênh{" "}
              {c.duplicate ? "giống nhau" : ""} · {p.rate} Hz ·{" "}
              {p.subtype?.replace("PCM_", "") ?? "—"} bit · đỉnh mẫu{" "}
              {levelText(p.peak)} · im dài nhất {c.quiet.toFixed(2)} s
            </output>
            <div className="fd-row">
              <button onClick={() => listen(p, "Đầu bản", 0, 5)}>
                Nghe đầu
              </button>
              <button
                onClick={() =>
                  listen(p, "Đuôi bản", Math.max(0, p.seconds - 5), 5)
                }
              >
                Nghe cuối
              </button>
            </div>
            {c.quiet >= 1 && box("quietOK", "Tôi đã kiểm khoảng im chủ ý")}
            {t.stems === "yes" && (
              <>
                <p>
                  Chọn cùng lúc các lớp đã đánh dấu. Xuất từ cùng mốc 0 kể cả
                  phần im. Tổng stem có thể khác master.
                </p>
                {files("Nhập các stem", true, (f) =>
                  perform(async () => {
                    const stems = await readStems(f, d);
                    return () =>
                      change({
                        check: { ...c, stems },
                        text: { ...t, origin: "", recheck: "yes" },
                      });
                  }),
                )}
                {included(d).map((n) => (
                  <button
                    key={n}
                    onClick={() => listen(c.stems[n], "Nghe riêng " + n)}
                  >
                    Nghe {n} · mẫu đầu khác 0 ở {c.stems[n].leading_zero}
                  </button>
                ))}
                {box(
                  "origin",
                  "Tôi xác nhận cùng gốc thời gian sau khi nghe trong DAW",
                )}
              </>
            )}
          </>
        )}
        <p role="status">
          {problems(d).join(" ") ||
            "Đủ kiểm tra định dạng. Chất lượng nghe cần đối chiếu riêng."}
        </p>
      </>
    );
  if (d.step === 8)
    return (
      <>
        <h3>{scenario[0]}</h3>
        <p>{scenario[1]}</p>
        {field("scope", "Phạm vi và thông tin còn thiếu")}
        {rows.length ? (
          <>
            <p>Khách giả lập · {scenario[2]}</p>
            {field("optionA", "Cách thứ nhất và mốc nghe")}
            {field("optionB", "Cách thứ hai và mốc nghe")}
            {field("reply", "Nhận hoặc từ chối sửa và ảnh hưởng tới mục tiêu")}
            <p>{scenario[3]}</p>
            {field("transfer", "Kết quả áp dụng sang đoạn mới")}
          </>
        ) : (
          <p>Lưu bản đầu để nhận yêu cầu sửa giả lập.</p>
        )}
      </>
    );
  const key = "giao" + t.chosen + "-";
  const notes = Object.fromEntries(
    publicFields.map(([k]) => [k, t[key + k] || ""]),
  );
  const open = unresolved(d.feedback, Number(t.chosen));
  const signature = JSON.stringify([t.chosen, notes, rows.length, open]);
  const issues = x ? problems(x) : [];
  return (
    <>
      <p>
        Đi từ Yêu cầu đến Tình huống để nhận phản hồi. Lưu thử A, B, C riêng.
        Chọn một bản đã đo, kể cả khi đã thử bản mới.
      </p>
      <label>
        Chốt bản giao
        <select
          value={t.chosen || ""}
          onChange={(e) => {
            stop();
            confirm("");
            link("");
            put("chosen", e.target.value);
          }}
        >
          <option value="">Chọn bản</option>
          {rows.map((r) => (
            <option key={r.revision} value={r.revision}>
              Bản {r.revision} ·{" "}
              {JSON.parse(r.payload).text.version || "Chưa đặt tên"}
            </option>
          ))}
        </select>
      </label>
      {x && selected && (
        <>
          <h3>Hồ sơ riêng · Bản {selected.revision}</h3>
          {open > 0 && (
            <p role="status">
              Chỉ giao nháp · còn {open} ý kiến mở trên bản này. Nội dung riêng
              không đi kèm.
            </p>
          )}
          <p>
            {x.text.goal} · {x.text.reply}
          </p>
          {x.check && restore(x)}
          {issues.length > 0 && (
            <p role="alert">
              {issues.join(" ")} Mở bản chọn để sửa tiếp rồi lưu bản mới.
            </p>
          )}
          {x.check && (
            <div className="fd-row">
              <button
                onClick={() =>
                  listen(x.check!.proof, "Bản giao " + selected.revision)
                }
              >
                Nghe bản giao
              </button>
              {markers(x).map((n, i) => (
                <button
                  key={i}
                  onClick={() =>
                    listen(
                      x.check!.proof,
                      "Bản giao " + selected.revision,
                      n,
                      6,
                    )
                  }
                >
                  Giao {i + 1} · {n.toFixed(2)} s
                </button>
              ))}
            </div>
          )}
          <details>
            <summary>Tự kiểm bảy tiêu chí · riêng tư</summary>
            {rubric.map((name, j) => (
              <div key={name}>
                {j === 5 && (
                  <small>
                    {issues.length ? "Cần kiểm" : "Có bằng chứng định dạng"} ·{" "}
                    {x.check?.proof.rate} Hz
                  </small>
                )}
                <div className="fd-row">
                  <Choice
                    label={name}
                    value={t[key + "state" + j] || "Chưa kiểm"}
                    list={[
                      "Chưa kiểm",
                      "Cần sửa",
                      "Tự đánh giá",
                      "Có nhận xét người nghe (tự khai)",
                    ]}
                    change={(v) => put(key + "state" + j, v)}
                  />
                  {field(key + "evidence" + j, "Căn cứ và mốc · " + name)}
                </div>
              </div>
            ))}
          </details>
          <p>
            Chỉ các ô dưới đây đi cùng âm thanh, hai mốc và số phiên bản. Không
            nhập thông tin riêng.
          </p>
          <div className="fd-answers">
            {publicFields.map(([k, title]) => field(key + k, title))}
          </div>
          <details>
            <summary>Xem trước hồ sơ xuất</summary>
            <h3>
              Bản {selected.revision} ·{" "}
              {markers(x)
                .map((n) => n.toFixed(2) + " s")
                .join(" / ")}
            </h3>
            {publicFields.map(([k, title]) => (
              <p key={k}>
                <strong>{title}</strong> · {notes[k] || "—"}
              </p>
            ))}
          </details>
          <output>
            {["index.html", "manifest.json", "master.wav", ...included(x)].join(
              " · ",
            )}
          </output>
          <label className="prod-box">
            <input
              type="checkbox"
              checked={accepted === signature}
              onChange={(e) => confirm(e.target.checked ? signature : "")}
            />
            Tôi có quyền chia sẻ các tệp và nội dung đã chọn
          </label>
          <button
            disabled={!!issues.length || accepted !== signature}
            onClick={() =>
              perform(async () => {
                const zip = await deliveryZip(
                  x,
                  selected.revision,
                  rows.map((r) => r.revision),
                  notes,
                  open,
                );
                return () => saveBlob(zip, "ban-giao.zip");
              })
            }
          >
            Xuất hồ sơ và bản giao ZIP
          </button>
        </>
      )}
    </>
  );
}
