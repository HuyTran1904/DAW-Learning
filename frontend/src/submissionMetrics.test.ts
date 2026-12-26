import { describe, it, expect } from "vitest";
import { blank, read } from "./CoachMemory";
import {
  compareMetric,
  dayOf,
  readEntries,
  reviewRecall,
  nextLesson,
  type Entry,
} from "./submissionMetrics";
import type { Lesson } from "./models";

const a: Entry = {
  kind: "groove",
  target: "0".repeat(64),
  date: 1,
  setup: "Lane 36",
  value: 20,
  used: 4,
  total: 4,
  note: "",
  extra: 0,
};
const key = "daw-coach-v1/demo";
describe("private review records", () => {
  it("reads old versions without silently inventing history", () => {
    for (const version of [1, 2])
      expect(
        read(JSON.stringify({ ...blank, key, version, submissions: [a] }), key)
          .submissions,
      ).toEqual([]);
  });
  it("strips media and rejects invalid or cross-project records", () => {
    const raw = JSON.stringify({
      ...blank,
      key,
      version: 3,
      submissions: [{ ...a, clip: "file", notes: [1, 2] }],
    });
    expect(read(raw, key).submissions).toEqual([a]);
    expect(() => read(raw, key + "2")).toThrow();
    for (const bad of [
      { date: -1 },
      { target: "old" },
      { value: NaN },
      { kind: "constructor" },
      { used: 5 },
      { extra: -1 },
      { note: "x".repeat(101) },
    ]) {
      expect(() => readEntries([{ ...a, ...bad }])).toThrow();
    }
    expect(() => readEntries(Array(49).fill(a))).toThrow();
  });
  it("does not equate an unmatched note with improvement", () => {
    expect(compareMetric({ ...a, value: 10 }, a)).toBe(-10);
    for (const changed of [
      { target: "1".repeat(64) },
      { used: 3 },
      { total: 5 },
      { setup: "Lane 48" },
      { extra: 1 },
    ]) {
      expect(compareMetric({ ...a, ...changed }, a)).toBeUndefined();
    }
  });
  it("uses the local learning calendar and actual prerequisites", () => {
    expect(dayOf(Date.parse("2026-12-01T18:00:00Z"))).toBe("2/12/2026");
    const base = {
      title: "Phách",
      level: "new",
      objective: "Đếm",
      minutes: 5,
      steps: 0,
      due: false,
      confirmed: false,
      reason: "",
    };
    const lessons: Lesson[] = [
      { ...base, id: "pulse", steps: 1, prerequisites: [] },
      { ...base, id: "groove", prerequisites: ["pulse"] },
    ];
    expect(nextLesson(lessons, "groove")?.id).toBe("pulse");
    lessons[0].steps = 3;
    expect(nextLesson(lessons, "groove")?.id).toBe("groove");
    lessons[0].due = true;
    expect(nextLesson(lessons, "groove")?.id).toBe("pulse");
  });
});

it("does not use an unrelated or incomplete history", () => {
  const prior = { ...a, date: 0 };
  const current = { ...a, date: 86400000 };
  expect(reviewRecall("mono co tien bo khong", [a], [])).toBeUndefined();
  expect(reviewRecall("bass co tien bo khong", [a], [])).toBeUndefined();
  expect(reviewRecall("tien bo", [a, prior], [])).toContain("Chưa có hai ngày");
  expect(reviewRecall("tien bo", [current, prior], [])).toContain("đo được");
  expect(
    reviewRecall("tien bo", [current, { ...prior, used: 2 }], []),
  ).toContain("Chưa có hai ngày");
  expect(reviewRecall("ngay mai luyen gi", [a], [])).toContain("5 phút");
});

it("rechecks a smaller timing error on a new phrase only after separate comparable days",async()=>{
  const {nextPractice}=await import("./submissionMetrics");
  const current={...a,date:86400001,value:8};
  expect(nextPractice([a])?.days).toBe(1);
  expect(nextPractice([a,{...current,date:8}])?.days).toBe(1);
  expect(nextPractice([a,current])?.task).toContain("câu mới");
  expect(nextPractice([a,{...current,setup:"Lane 38"}])?.days).toBe(1);
  expect(nextPractice([a,{...current,extra:1}])?.days).toBe(0);
  expect(nextPractice([a,{...current,kind:"lowend"}])?.task).not.toContain("đã giảm");
});
