import { duration, type ProductionData } from "./productionDelivery";
import type { PageRow } from "./models";
import { sha } from "./studyPack";
export const authors = ["Tự nhận xét", "Mô phỏng", "Người nghe tại máy"];
export const decisions = [
  "Còn mở",
  "Đã sửa",
  "Giữ nguyên có lý do",
  "Cần hỏi lại",
  "Ngoài phạm vi",
];
export type Comment = {
  id: string;
  project: string;
  revision: number;
  file: string;
  author: string;
  start: number;
  end: number;
  unit: "Giây" | "Ô";
  observation: string;
  wish: string;
};
export type Action = {
  revision: number;
  position: number;
  control: number;
  decision: string;
  why: string;
  heard: boolean;
  confirmed: boolean;
};
export type Feedback = {
  note: Comment;
  alternatives: Comment[];
  actions: Action[];
};
export const snapshot = (rows: PageRow[], revision: number): ProductionData =>
  JSON.parse(rows[revision - 1].payload);
export const fileId = (d: ProductionData) =>
  sha(
    new Blob([
      JSON.stringify([
        d.external,
        d.mix,
        d.rate,
        d.bits,
        d.cut,
        d.check?.proof,
        d.check?.stems,
      ]),
    ]),
  );
export function region(n: Comment, d: ProductionData) {
  const scale = (x: number) =>
    n.unit === "Ô" ? ((x - 1) * 240) / d.mix.piece.bpm : x;
  const start = scale(n.start),
    end = scale(n.end);
  if (
    ![n.start, n.end, start, end].every(Number.isFinite) ||
    end < start ||
    start < 0 ||
    start >= duration(d) ||
    end > duration(d) ||
    (n.unit === "Ô" &&
      (d.external || ![n.start, n.end].every(Number.isInteger)))
  )
    throw Error("Mốc ngoài vùng nghe. Chọn lại trên bản gốc.");
  return {
    start,
    end,
    from: Math.max(0, start - 1),
    seconds: Math.min(duration(d), end + 1) - Math.max(0, start - 1),
  };
}
function check(
  condition: unknown,
  message = "Phiếu sai cấu trúc hoặc còn thiếu nội dung.",
): asserts condition {
  if (!condition) throw Error(message);
}
export async function acceptNote(
  raw: unknown,
  project: string,
  rows: PageRow[],
) {
  const n = raw as Comment;
  check(
    n &&
      Object.keys(n).sort().join(",") ===
        "author,end,file,id,observation,project,revision,start,unit,wish",
  );
  check(
    typeof n.id === "string" &&
      /^[a-f0-9-]{36}$/.test(n.id) &&
      authors.includes(n.author) &&
      ["Ô", "Giây"].includes(n.unit),
  );
  check(
    [n.observation, n.wish].every(
      (x) => typeof x === "string" && x.trim() && x.length <= 320,
    ),
  );
  check(
    n.project === project,
    "Phiếu thuộc dự án khác. Mở sổ gốc rồi nhập lại.",
  );
  check(
    Number.isInteger(n.revision) && rows[n.revision - 1],
    "Chưa có phiên bản trong phiếu.",
  );
  const d = snapshot(rows, n.revision);
  check(
    n.file === (await fileId(d)),
    "Sai phiên bản âm thanh. Mở lại bản " + n.revision + " của sổ gốc.",
  );
  region(n, d);
  return n;
}
export function mergeNote(items: Feedback[], n: Comment) {
  const found = items.find((f) => f.note.id === n.id);
  if (!found) return [...items, { note: n, actions: [], alternatives: [] }];
  check(
    found.note.file === n.file && found.note.revision === n.revision,
    "Mã nhận xét đã thuộc bản khác.",
  );
  if (
    [found.note, ...found.alternatives].some((x) =>
      Object.entries(x).every(([k, v]) => n[k as keyof Comment] === v),
    )
  )
    return items;
  return items.map((f) =>
    f === found ? { ...f, alternatives: [...f.alternatives, n] } : f,
  );
}
export const unresolved = (feedback: Feedback[] = [], revision: number) =>
  feedback.filter((f) => {
    const a = f.actions.find((x) => x.revision === revision);
    return (
      !a ||
      !a.why.trim() ||
      !a.heard ||
      !a.confirmed ||
      !["Đã sửa", "Giữ nguyên có lý do", "Ngoài phạm vi"].includes(a.decision)
    );
  }).length;
