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

test("latest ratings on distinct local days govern the next prompt, including corrected days", () => {
  const a = { skill: "ref-fl-slip", repeat: true };
  const one = new Date(2026, 1, 10, 23, 55).getTime();
  const two = new Date(2026, 1, 11, 0, 10).getTime();
  const [item] = reviewSchedule([
    { ...a, date: two - 1000 },
    { ...a, date: one },
    { ...a, date: two, repeat: false },
  ]);
  expect(item.repeatDays).toBe(1);
  expect(item.days).toEqual([{ date: two, repeat: false }, { date: one, repeat: true }]);
  expect(item.latestRepeat).toBe(false);
  expect(item.count).toBe(3);
  expect(item.repeat).toBe(2);
  expect(item.due).toBe(new Date(2026, 1, 14, 0, 10).getTime());
});

test("one local day has one final rating even if a later attempt replaces it", () => {
  const date = new Date(2026, 2, 3, 9).getTime();
  const [item] = reviewSchedule([
    { date: date + 1000, skill: "ref-fl-slip", repeat: false },
    { date, skill: "ref-fl-slip", repeat: true },
  ]);
  expect(item.days).toHaveLength(1);
  expect(item.repeatDays).toBe(0);
});

test("a new rating selects the latest example without splitting the skill", () => {
  const skill = "ref-mt-diatonicchordsinminor";
  const prior = { skill, date: 100, repeat: true, example: "ref-minor-a" };
  const current = { ...prior, date: 200, example: "ref-minor-d" };
  const schedule = reviewSchedule([prior, current]);
  expect(schedule).toHaveLength(1);
  expect(schedule[0].example).toBe("ref-minor-d");
  expect(reviewSchedule([current, { skill, date: 300, repeat: false }])[0].example).toBeUndefined();
});
