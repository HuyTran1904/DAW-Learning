import type { Deliverable, RecordEntry, StudyLog, Unit } from "./models";
import { Link } from "react-router-dom";
import { products } from "./styleBriefs";

const required: Record<string, number> = {
  "Z02.10": 1,
  "F05.10": 5,
  "P07.10": 5,
  "I08.10": 5,
  "A08.10": 3,
  "R05.10": 3,
};
const blank = (): Deliverable => ({
  name: "",
  origin: "",
  first: "",
  response: "",
  final: "",
  receipt: "",
  source: "self",
});
const sources = {
  self: "Tự phản biện",
  scenario: "Đề mô phỏng",
  listener: "Người nghe thật · tự khai, chưa xác nhận",
};
export function missingWork(e: StudyLog, submitted: boolean) {
  const count = required[e.unit],
    works = e.works ?? [];
  if (!count || e.brief !== 1) return "";
  if (
    works.length < count ||
    works.some((w) => Object.values(w).some((v) => !v.trim()))
  )
    return "Bổ sung hồ sơ sản phẩm và kết quả mở lại.";
  if (
    works.some(
      (w) => w.first.trim().toLowerCase() === w.final.trim().toLowerCase(),
    )
  )
    return "Ghi riêng bản đầu và bản cuối.";
  if (
    (["name", "final"] as const).some(
      (field) =>
        new Set(works.map((w) => w[field].trim().toLowerCase())).size < count,
    )
  )
    return "Kiểm tra trùng sản phẩm hoặc phiên bản.";
  if (e.unit === "R05.10" && (!submitted || !e.handover?.trim()))
    return "Nộp bản đầu, nhận đề đổi rồi kiểm gói giao mới.";
  return "";
}
export function WorkForm({
  e,
  patch,
  submitted,
}: {
  e: StudyLog;
  patch: (p: Partial<StudyLog>) => void;
  submitted: boolean;
}) {
  const count = required[e.unit];
  if (!count || e.brief !== 1) return null;
  const works = Array.from(
    { length: count },
    (_, i) => e.works?.[i] ?? blank(),
  );
  return (
    <section>
      <h2>Hồ sơ sản phẩm · {count}</h2>
      <p>
        {products["ZFPIAR".indexOf(e.unit[0])]} Chỉ ghi mã bản lưu trên máy. Một
        tác phẩm đổi tên hay xuất lại vẫn tính một lần.
      </p>
      {works.map((w, i) => {
        const set = (p: Partial<Deliverable>) =>
          patch({ works: works.map((r, j) => (i === j ? { ...w, ...p } : r)) });
        const field = (
          k: Exclude<keyof Deliverable, "source">,
          title: string,
          n: number,
        ) => (
          <label>
            {title}
            <textarea
              value={w[k]}
              maxLength={n}
              rows={n > 200 ? 2 : 1}
              onChange={(ev) => set({ [k]: ev.target.value })}
            />
          </label>
        );
        return (
          <details key={i}>
            <summary>
              {i + 1} · {w.name || "Ghi sản phẩm"}
            </summary>
            {field("name", "Tên và mục đích", 100)}
            {field(
              "origin",
              "Nguồn, quyền, credit và mã dự án trước nếu có",
              160,
            )}
            {field("first", "Bản đầu · tên phiên bản và mốc cần sửa", 160)}
            <label>
              Nguồn phản hồi
              <select
                value={w.source}
                onChange={(ev) =>
                  set({ source: ev.target.value as Deliverable["source"] })
                }
              >
                {Object.entries(sources).map(([k, v]) => (
                  <option key={k} value={k}>
                    {v}
                  </option>
                ))}
              </select>
            </label>
            {field("response", "Nhận xét, sửa gì và vì sao", 320)}
            {field("final", "Tên tệp bản cuối", 160)}
            {field("receipt", "Mốc nghe khi mở lại, kết quả và giới hạn", 320)}
          </details>
        );
      })}
      {e.unit === "R05.10" && submitted && (
        <>
          <h3>Thay đổi mô phỏng sau bản đầu</h3>
          <p>
            Đổi thứ tự hai bài và thêm bản không giọng. Giao lại hoặc ghi rõ
            phần thiếu nguồn. Không gửi tệp ra ngoài.
          </p>
          <label>
            Danh mục tệp, credit, case study, lịch sử thay đổi và kiểm mở gói
            <textarea
              rows={6}
              maxLength={1500}
              value={e.handover ?? ""}
              onChange={(ev) => patch({ handover: ev.target.value })}
            />
          </label>
        </>
      )}
    </section>
  );
}
export function StudyProgress({ rows }: { rows: RecordEntry[] }) {
  const checks = rows.filter((r) => r.entry.state === "checked");
  const completed = new Set(checks.map((r) => r.entry.unit));
  return (
    <details>
      <summary>
        Hồ sơ sản phẩm và lịch ôn · {completed.size} bài đã tự kiểm
      </summary>
      <p>
        Tự nghe, số đo và tự khai làm lại được lưu riêng. Không có dấu duyệt tự
        động. Đánh giá người thật vẫn cần hai lần thực hiện độc lập và lý do
        viết rõ.
      </p>
      {Object.keys(required).map((id, i) => {
        const works = checks
          .filter((r) => r.entry.unit === id && r.entry.brief === 1)
          .at(-1)?.entry.works;
        return (
          <p key={id}>
            <Link to={"/learn/self/" + id}>
              Cấp {i} ·{" "}
              {works?.length
                ? works.map((w) => w.name).join(" · ")
                : "Thiếu hồ sơ"}
            </Link>{" "}
            · {products[i]}
          </p>
        );
      })}
      {[...completed].map((id) => {
        const relevant = checks.filter((r) => r.entry.unit === id);
        const due = Date.parse(relevant[0].saved) + 48 * 3600000;
        const attempt = relevant.find(
          (r) => r.entry.independent && Date.parse(r.saved) >= due,
        );
        return (
          <p key={id}>
            <Link to={"/learn/self/" + id}>{id}</Link> ·{" "}
            {attempt
              ? "Tự khai đã làm lại sau 48 giờ. Hãy đổi dự án."
              : Date.now() >= due
                ? "Đến hạn. Tự làm đề khác."
                : "Ôn từ " + new Date(due).toLocaleString("vi")}
          </p>
        );
      })}
    </details>
  );
}
export function nextStudy(u: Unit, e: StudyLog, checked: boolean): string {
  if (!e.marker.trim())
    return "Chọn đoạn ngắn và ghi mốc trước. Chưa có chỗ để đối chiếu.";
  if (e.ratings[0] === 0)
    return (
      "Ôn thao tác nền " +
      (u.prior || "ở bài này") +
      " rồi thử lại trên bản sao."
    );
  if (e.ratings[1] === 0)
    return "Thử cặp khác biệt rõ hơn ở cùng mức, sau đó giảm dần khác biệt.";
  if (checked && e.independent)
    return "Thử áp dụng quyết định này vào dự án khác và kiểm sau một tuần.";
  if (checked) return "So lại sau khi nghỉ và làm đề mới với chất liệu khác.";
  return "Nghe trước và sau cùng mốc. Ghi một tác dụng và một điều chưa chắc.";
}
