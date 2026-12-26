import type { Attempt } from "./CoachMemory";

export function reviewSchedule(attempts: Attempt[]) {
  const groups = new Map<string, Attempt[]>();
  for (const attempt of attempts) {
    const group = groups.get(attempt.skill) ?? [];
    group.push(attempt);
    groups.set(attempt.skill, group);
  }
  return Array.from(groups, ([name, items]) => {
    // Keep the full attempt log but use only the final self-assessment
    // for each local calendar day. Backups may be out of order.
    const byDay = new Map<string, { date: number; repeat: boolean }>();
    for (const { date, repeat } of items.sort((a, b) => b.date - a.date)) {
      const key = new Date(date).toDateString();
      if (!byDay.has(key)) byDay.set(key, { date, repeat });
    }
    const latest = items[0];
    const days = Array.from(byDay.values());
    const repeats = items.filter((item) => item.repeat);
    const due = new Date(latest.date);
    due.setDate(due.getDate() + (latest.repeat ? 1 : 3));
    return {
      name,
      example: latest.example,
      label: latest.title || name,
      count: items.length,
      repeat: repeats.length,
      days,
      latestRepeat: latest.repeat,
      repeatDays: days.filter(day => day.repeat).length,
      due: due.getTime(),
      topic: /^ref-[a-z0-9-]{1,44}$/.test(name) ? name : undefined,
    };
  }).sort((a, b) => a.due - b.due || b.repeatDays - a.repeatDays);
}

export type ReviewItem = ReturnType<typeof reviewSchedule>[number];

export function nextPractice(item: ReviewItem): string {
  const [current, prior] = item.days;
  if (!prior)
    return "Thử lại ở một buổi khác để có hai ngày đối chiếu.";
  if (current.repeat && prior.repeat)
    return "Tách một bước còn vướng. Nghe cùng đoạn trước và sau khi đổi riêng bước đó.";
  if (current.repeat)
    return "Quay về ví dụ đã tự kiểm tra, rồi thử lại trên đoạn vừa gặp khó.";
  if (prior.repeat)
    return "Thử làm lại trên một đoạn khác trước khi xem hướng dẫn.";
  return "Thử giải thích lựa chọn của bạn và nghe lại trên một ví dụ mới.";
}

export function progressSummary(item: ReviewItem): string {
  const history = item.days.slice(0, 2).reverse().map(({ date, repeat }) =>
    new Date(date).toLocaleDateString("vi-VN") + (repeat ? " cần tập lại" : " đã tự kiểm tra"),
  );
  return item.label + " · " + history.join(" → ") +
    ". Đây là tự đánh giá, chưa xác nhận mức thành thạo. " + nextPractice(item);
}
