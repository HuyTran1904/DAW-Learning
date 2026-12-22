import type { Attempt } from "./CoachMemory";

export function reviewSchedule(attempts: Attempt[]) {
  const groups = new Map<string, Attempt[]>();
  for (const attempt of attempts) {
    const group = groups.get(attempt.skill) ?? [];
    group.push(attempt);
    groups.set(attempt.skill, group);
  }
  return Array.from(groups, ([name, items]) => {
    const latest = items.reduce((a, b) => (b.date > a.date ? b : a));
    const repeats = items.filter((item) => item.repeat);
    const days = new Set(repeats.map((item) => new Date(item.date).toDateString()));
    const due = new Date(latest.date);
    due.setDate(due.getDate() + (latest.repeat ? 1 : 3));
    return {
      name,
      label: latest.title || name,
      count: items.length,
      repeat: repeats.length,
      repeatDays: days.size,
      due: due.getTime(),
      topic: /^ref-[a-z0-9-]{1,44}$/.test(name) ? name : undefined,
    };
  }).sort((a, b) => a.due - b.due || b.repeatDays - a.repeatDays);
}

export type ReviewItem = ReturnType<typeof reviewSchedule>[number];
