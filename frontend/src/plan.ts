import type { Library } from "./models";
export function nextAction({
  draft,
  results,
  rewards,
  lessons,
  resume,
  suggested,
  path,
}: Library) {
  const editing =
    draft.revision > 0 && !(draft.step === 4 && results[0]?.passed);
  const clap = {
    to: "/practice/clap",
    label: draft.revision ? "Học tiếp" : "Bắt đầu học",
    kind: "clap",
  };
  if (editing || !rewards.clap_today) return clap;
  if (rewards.eq_today < 3)
    return { to: "/practice", label: "Nghe lượt tiếp", kind: "listen" };
  if (rewards.review_due) return { ...clap, label: "Ôn lại", kind: "review" };
  const lesson =
    lessons.find((l) => l.due) ||
    [resume, ...suggested, ...path, ...lessons.map((l) => l.id)]
      .map((id) =>
        lessons.find((l) => l.id === id && l.steps < 3 && id !== "midi_edit"),
      )
      .find(Boolean);
  return lesson
    ? {
        to: "/learn/" + lesson.id,
        label: lesson.due ? "Ôn lại" : "Học tiếp",
        kind: "course",
        lesson,
      }
    : { kind: "end", label: "Chọn bài tự luyện", to: "/practice" };
}
