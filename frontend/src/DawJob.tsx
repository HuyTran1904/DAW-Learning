import { useState } from "react";
import { Link } from "react-router-dom";
import type { Notebook } from "./models";
import type { Source, Receipt } from "./dawExchange";
import type { Panel } from "./DawReturn";
import { unresolved } from "./productionReview";
import { standard, videoZip, withoutLead } from "./videoDelivery";
import { checkedAudio } from "./productionDelivery";
import { saveBlob } from "./song";
import { scenarios } from "./ProductionDeliveryPanel";
import { sha } from "./studyPack";

const prompts = [
  "Phạm vi ban đầu",
  "Sản phẩm giao",
  "Hạn dự kiến",
  "Số lượt sửa",
  "Câu hỏi cho khách",
  "Phần trong phạm vi và phần cần xác nhận thêm",
  "Phút thực tế tự khai",
  "Lý do chọn bản",
  "Ghi chú gửi khách",
];
const hints = [
  "Tách thời lượng và số biến thể khỏi số lần sửa.",
  "So điểm vào lời trước và sau, kiểm cả câu kết.",
  "Đọc lại WAV ở thư mục sạch. So mã bản, đầu và đuôi.",
];
export type Job = {
  variant: boolean;
  text: string[];
  help: number[];
  first: string;
  long: string;
  short: string;
  extra: boolean;
  requested: boolean;
  delivered?: string;
  draft?: boolean;
};
const fresh = (): Job => ({
  variant: false,
  text: prompts.map(() => ""),
  help: [],
  first: "",
  long: "",
  short: "",
  extra: false,
  requested: false,
});
const revision = (id: string) => Number(id.split("-")[1]);
export function DawJob({
  book,
  lane,
  library,
  perform,
  play,
  save,
  e,
  busy,
  stop,
}: Panel & { book: Notebook; lane: string; library: Source[] }) {
  const [j, set] = useState<Job>(e.job ?? fresh()),
    [rights, confirm] = useState(false);
  const mixes = library.filter((x) => x.id.startsWith("mix-"));
  const get = (id: string) => mixes.find((x) => x.id === id)?.d;
  const a = get(j.long),
    b = get(j.short);
  const lead = !!a && !a.external && j.extra;
  const feedback = mixes.at(-1)?.d.feedback;
  const open =
    (a ? unresolved(feedback ?? a.feedback, revision(j.long)) : 0) +
    (b ? unresolved(feedback ?? b.feedback, revision(j.short)) : 0) +
    (lead ? 0 : 1);
  function change(p: Partial<Job>) {
    stop();
    confirm(false);
    set({ ...j, ...p, delivered: undefined });
  }
  const field = (i: number) => (
    <label key={i}>
      {prompts[i]}
      <input
        maxLength={240}
        value={j.text[i]}
        onChange={(ev) =>
          change({
            text: j.text.map((x, k) => (k === i ? ev.target.value : x)),
          })
        }
      />
    </label>
  );
  const help = (k: number) =>
    j.help.includes(k) ? (
      <small>{hints[k]}</small>
    ) : (
      <button onClick={() => change({ help: [...j.help, k] })}>
        Xin giúp · {["Kế hoạch", "Sửa bài", "Kiểm giao"][k]}
      </button>
    );
  const pick = (key: "long" | "short" | "first", label: string) => (
    <div className="fd-row">
      <label>
        {label}
        <select
          value={j[key]}
          onChange={(ev) => change({ [key]: ev.target.value, extra: false })}
        >
          <option value="">Chọn phiên bản</option>
          {mixes.map((x) => (
            <option key={x.id} value={x.id}>
              {x.label} ·{" "}
              {x.d.check
                ? x.d.check.proof.seconds.toFixed(2) + " s"
                : "chưa đo"}
            </option>
          ))}
        </select>
      </label>
      {get(j[key])?.check && (
        <button
          onClick={() =>
            perform(async () => {
              const audio = await checkedAudio(get(j[key])!);
              return () => play(audio, label + " · " + revision(j[key]));
            })
          }
        >
          Nghe {label}
        </button>
      )}
    </div>
  );
  const entry = (job: Job, delta: string[]): Receipt => ({
    id: crypto.randomUUID(),
    kind: "web",
    plan: {
      ...e.plan,
      source: job.long || job.first || e.plan.source,
      lesson: 6,
    },
    job,
    decision: job.delivered
      ? job.draft
        ? "Gói nháp"
        : "Gói giao"
      : "Kế hoạch",
    reason: job.text[7],
    delta,
  });
  const ready =
    !!a &&
    !!b &&
    !!j.first &&
    j.text.every((x) => x.trim()) &&
    (lead || j.requested) &&
    j.long !== j.short;
  return (
    <details open={!!e.job}>
      <summary>Nhận việc độc lập · video 30 và 15 giây</summary>
      <fieldset disabled={busy}>
        <p>
          {scenarios[["pop", "rap", "house", "final"].indexOf(lane)][0]} · Khách
          cần nhạc đệm cho video 30 s và bản rút 15 s. WAV stereo 48 kHz, 24
          bit.
        </p>
        <button
          onClick={() => {
            stop();
            set({ ...fresh(), variant: !j.variant });
            confirm(false);
          }}
        >
          Đề mới · {j.variant ? "Gốc" : "Biến thể"}
        </button>
        <p>
          Lời đọc vào giây {j.variant ? 6 : 4}. Ghi phương án riêng, dùng các
          bản đã lưu trong Sản xuất.
        </p>
        {[0, 1, 2, 3, 4].map(field)}
        {help(0)}
        {pick("first", "Bản đầu")}
        {j.first && (
          <>
            <h3>Thay đổi sau bản đầu</h3>
            <p>
              Khách muốn lời vào sớm một giây, giữ điểm kết và thêm bản chính
              không có lớp dẫn.
            </p>
            {[5, 6, 7].map(field)}
            {help(1)}
            {pick("long", "Bản chính 30 s")}
            {pick("short", "Bản rút 15 s")}
            {a && !a.external && (
              <label>
                <input
                  type="checkbox"
                  checked={j.extra}
                  onChange={() => change({ extra: !j.extra })}
                />{" "}
                Kèm bản bỏ lớp dẫn từ nốt gốc
              </label>
            )}
            {lead ? (
              <button
                onClick={() =>
                  perform(async () => {
                    const audio = withoutLead(a!);
                    return () => play(audio, "Bản bỏ lớp dẫn");
                  })
                }
              >
                Nghe không có lớp dẫn
              </button>
            ) : (
              <label>
                <input
                  type="checkbox"
                  checked={j.requested}
                  onChange={() => change({ requested: !j.requested })}
                />{" "}
                Cần xin project hoặc stem
              </label>
            )}
            {a && (
              <Link
                to={"/learn/foundation/production?lane=" + lane}
                state={{
                  foundationBook: book,
                  returnPoint: {
                    book,
                    kind: "production",
                    lane,
                    revision: revision(j.long),
                    step: 9,
                    cursor: 0,
                    compare: revision(j.long),
                    heard: "",
                    draft: {
                      ...a,
                      feedback: feedback ?? a.feedback,
                      text: { ...a.text, chosen: String(revision(j.long)) },
                    },
                  },
                }}
              >
                Mở hồ sơ riêng · bản {revision(j.long)}
              </Link>
            )}
            {field(8)}
            {help(2)}
            <small>
              {open} yêu cầu mở · {lead ? "Ba WAV" : "Hai WAV"} và danh mục, ghi
              chú khách. Không gửi tự động.
            </small>
            <label>
              <input
                type="checkbox"
                checked={rights}
                onChange={() => confirm(!rights)}
              />{" "}
              Có quyền và xác nhận đúng phạm vi gói
            </label>
            <button
              disabled={!rights || !ready}
              onClick={() =>
                perform(async () => {
                  const pack = await videoZip(
                    [revision(j.long), revision(j.short)],
                    [a!, b!],
                    standard,
                    [j.text[8], j.text[8]],
                    open,
                    lead,
                  );
                  const delivered = await sha(pack.blob);
                  return () => {
                    void save(
                      entry(
                        { ...j, delivered, draft: pack.draft },
                        pack.entries.map(
                          (x) =>
                            x.name +
                            " · bản " +
                            x.revision +
                            " · " +
                            x.frames +
                            " mẫu · " +
                            x.issues.join(" "),
                        ),
                      ),
                    ).then((ok) => {
                      if (ok)
                        saveBlob(
                          pack.blob,
                          pack.draft ? "video-draft.zip" : "video.zip",
                        );
                    });
                  };
                })
              }
            >
              Kiểm và đóng gói nhận việc
            </button>
          </>
        )}
        <button
          onClick={() => void save(entry({ ...j, delivered: undefined }, []))}
        >
          Lưu kế hoạch riêng
        </button>
        {j.delivered && (
          <output>
            {j.draft ? "Gói nháp" : "Gói giao"} · SHA-256 {j.delivered}
          </output>
        )}
      </fieldset>
    </details>
  );
}
