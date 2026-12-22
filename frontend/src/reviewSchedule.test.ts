import { expect, test } from "vitest";
import { reviewSchedule } from "./reviewSchedule";

test("a later correction reschedules the chapter even if the backup is unordered", () => {
  const start = new Date(2026, 11, 1, 10).getTime();
  const item = { skill: "ref-fl-glue", date: start, repeat: true };
  const attempts = [
    item, { ...item, date: start + 3000 },
    { ...item, date: new Date(2026, 11, 3, 10).getTime(), repeat: false },
    { ...item, skill: "ref-fl-slip", date: start + 5000 },
  ];
  const [first, second] = reviewSchedule(attempts);
  expect(first.topic).toBe("ref-fl-slip");
  expect(second).toMatchObject({ count: 3, repeat: 2, repeatDays: 1 });
  expect(new Date(second.due)).toEqual(new Date(2026, 11, 6, 10));
  expect(attempts[0]).toBe(item);
});

test("two separate practice days are distinct from two clicks, metrics have no chapter", () => {
  const [metric] = reviewSchedule([1, 2].map((day) => ({
    skill: "mono", repeat: true, date: new Date(2026, 0, day, 10).getTime(),
  })));
  expect(metric.topic).toBeUndefined();
  expect(metric.repeatDays).toBe(2);
  expect(reviewSchedule([])).toEqual([]);
});
