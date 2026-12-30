import type { UnitCard, RecordEntry } from "./models";
import { reviewDates } from "./studyReview";
export const starts: Record<string, string> = {
  "Chưa cài": "/learn/try",
  "Mới dùng FL Studio": "Z01.01",
  "Không nghe tiếng": "Z01.08",
  "Vòng lặp": "P06.01",
  "Bố cục": "I08.01",
  "Bản thu": "I04.09",
  "Lời bị chìm khi phối": "I05.07",
  "Kiểm kick và bass": "P02.06",
  "Đổi hòa âm": "A01.10",
  "Tập nhận việc": "R01.10",
  "Luyện tai riêng": "/practice/ear",
};
export const startFor = (material: string) =>
  Object.hasOwn(starts, material) ? starts[material] : "";
export const demoGoal = "Hoàn thiện demo";
export const studyMinutes = (card: UnitCard) =>
  card.durations?.length === 3
    ? card.durations.reduce((a, b) => a + b, 0)
    : card.minutes;
export function destination(settings: string[], material: string) {
  const [experience, daw, , , , goal] = settings;
  return (
    startFor(material) ||
    (daw === "Chưa cài"
      ? startFor(daw)
      : goal === "Hoàn thiện demo"
        ? ""
        : experience === "Đã làm beat" && goal === "Làm beat"
          ? "P02.06"
          : "Z01.01")
  );
}
export const choicesKey = "study.situation.16";
export function situation() {
  try {
    const v = localStorage.getItem(choicesKey) ?? "";
    return startFor(v) || v === demoGoal ? v : "";
  } catch {
    return "";
  }
}
export function choose(value: string) {
  try {
    localStorage.setItem(choicesKey, value);
    return true;
  } catch {
    return false;
  }
}
export function studyPlan(
  cards: UnitCard[],
  rows: RecordEntry[],
  id: string,
  first: string,
  now: number,
  explicit = false,
  projectDraft = false,
) {
  const grouped = new Map<string, RecordEntry[]>();
  for (const row of rows) {
    const key = row.entry.unit;
    const list = grouped.get(key) ?? [];
    list.push(row);
    grouped.set(key, list);
  }
  const checked = new Set(
    rows
      .filter((r) => r.entry.state === "checked" && r.entry.brief === 1)
      .map((r) => r.entry.unit),
  );
  const dues = [...grouped]
    .flatMap(([unit, h]) =>
      reviewDates(h)
        .filter(
          (r) =>
            !r.done &&
            r.at <= now &&
            (r.challenge !== "week" || h.some((v) => v.entry.version === 91)),
        )
        .map((r) => ({ ...r, unit })),
    )
    .sort((a, b) => a.at - b.at);
  const due = dues[0];
  const latest = [...grouped.values()].map((h) => h[h.length - 1]);
  const unfinished = latest.filter((r) =>
    ["read", "draft", "submitted"].includes(r.entry.state),
  );
  const draft =
    unfinished.find((r) => r.entry.unit === id) ??
    unfinished.sort((a, b) => Date.parse(b.saved) - Date.parse(a.saved))[0];
  const weak = latest.find(
    (r) => r.entry.state === "checked" && r.entry.ratings.includes(0),
  );
  id = draft?.entry.unit ?? weak?.entry.unit ?? id;
  const current = grouped.get(id)?.at(-1)?.entry;
  const i = cards.findIndex((c) => c.id === id);
  const repeated = [
    ...new Map(
      (grouped.get(id) ?? []).map((r) => [r.entry.brief, r.entry]),
    ).values(),
  ].filter((e) => e.state === "checked" && e.ratings.includes(0)).length;
  const gap = current?.state === "checked" && current.ratings.includes(0);
  const next =
    current?.state === "checked" && i >= 0 && !gap
      ? cards.slice(i + 1).find((c) => !checked.has(c.id))
      : undefined;
  const review = !explicit && !draft && due;
  const unit = explicit
    ? first
    : (draft?.entry.unit ?? due?.unit ?? next?.id ?? (current ? id : first));
  const card = cards.find((c) => c.id === unit);
  return {
    focusProject: projectDraft && !explicit && !draft,
    draft: draft?.entry,
    reason: explicit
      ? "Bạn đã chọn đổi hướng. Sổ và lịch ôn vẫn được giữ."
      : draft
        ? current?.state === "submitted"
          ? "Bài đã nộp, còn chờ bạn tự kiểm."
          : "Tiếp tục đúng bước của bản nháp đang làm."
        : review
          ? "Đến hạn ôn. Làm lại với chất liệu khác."
          : gap
            ? repeated > 1
              ? "Nhiều đề còn tiêu chí ở mức 0. Kiểm lại thao tác nền."
              : "Bạn tự ghi một tiêu chí mức 0. Hãy làm đề khác trước khi đi tiếp."
            : next
              ? "Đã tự kiểm bài trước. Thử bước kế, chưa xác nhận thành thạo."
              : current?.files.some((f) => f.peak === 0)
                ? "Có tệp có đỉnh bằng 0. Kiểm tra đường tín hiệu và xuất lại."
                : current?.help
                  ? "Lượt trước đã dùng gợi ý. Thử lại một bước trước khi mở thêm."
                  : current
                    ? "Mở đúng sổ và bước đã lưu."
                    : "Điểm bắt đầu theo mục tiêu bạn chọn. Có thể đổi trong mục lục.",
    checked: checked.size,
    due,
    dues,
    unit,
    card,
    current: grouped.get(unit)?.at(-1)?.entry,
    action: explicit
      ? "Mở theo mục tiêu"
      : review
        ? "Ôn lại · " + due.label
        : next
          ? "Bài tiếp theo"
          : current
            ? "Tiếp tục"
            : "Mở bài",
  };
}
