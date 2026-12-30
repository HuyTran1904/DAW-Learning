import { describe, it, expect } from "vitest";
import type { UnitCard, RecordEntry } from "./models";
import { studyPlan } from "./StudyHome";

const hour = 3600000;
const cards = ["Z01.01", "Z01.02", "Z01.03"].map(
  (id) =>
    ({
      id,
      module: "Z",
      mode: 1,
      level: 0,
      legacy: [],
      prior: "",
      version: 91,
      minutes: 9,
      goal: id,
      listen: id,
    }) satisfies UnitCard,
);
const first = cards[0].id;
const log = (
  brief: number,
  unit = first,
  pass = true,
  independent = false,
): RecordEntry => ({
  revision: brief,
  saved: new Date(brief === 1 ? 0 : 49 * hour).toISOString(),
  entry: {
    brief,
    unit,
    state: "checked",
    independent,
    files: [],
    help: 0,
    marker: "",
    choice: "",
    reason: "",
    result: "",
    confidence: "",
    product: "",
    context: "",
    feedback: "",
    timing: "",
    version: 91,
    ratings: [pass ? 1 : 0],
    challenge: brief === 1 ? "main" : "recall",
  },
});
describe("calendar and notebook priority", () => {
  it("recommends next unit without inferring mastery", () => {
    const plan = studyPlan(cards, [log(1)], first, first, hour);
    expect(plan.unit).toBe("Z01.02");
    expect(plan.checked).toBe(1);
    expect(plan.reason).toContain("chưa xác nhận");
  });
  it("weekly review stays due until an independent attempt", () => {
    const rows = [log(1), log(2, first, true, true)];
    expect(studyPlan(cards, rows, first, first, 50 * hour).dues).toHaveLength(
      0,
    );
    const weekly = studyPlan(cards, rows, first, first, 168 * hour);
    expect(weekly.due.challenge).toBe("week");
    expect(weekly.unit).toBe(first);
  });
  it("does not count several saves of one attempt as multiple failures", () => {
    const row = log(1, first, false);
    expect(studyPlan(cards, [row, row], first, first, 0).reason).not.toContain(
      "Nhiều đề",
    );
    const plan = studyPlan(
      cards,
      [row, { ...log(2, first, false), saved: new Date(hour).toISOString() }],
      first,
      first,
      hour * 2,
    );
    expect(plan.reason).toContain("Nhiều đề");
    expect(plan.unit).toBe(first);
  });
});

import { startFor, studyMinutes } from "./studyDecision";
import { initialSong, songProgress } from "./songCourse";
it("T02/T07/T08 routes by actual material, not genre or assumed harmony", () => {
  expect(startFor("Hoàn thiện demo")).toBe("");
  expect(startFor("Vòng lặp")).toBe("P06.01");
  expect(startFor("Bố cục")).toBe("I08.01");
  expect(startFor("Đổi hòa âm")).toBe("A01.10");
  expect(studyMinutes({ ...cards[0], durations: [5, 10, 60] })).toBe(75);
});
it("T03 keeps a pending step even when another unit is due", () => {
  const pending = log(1, "Z01.03");
  pending.entry.state = "draft";
  pending.entry.step = 4;
  const plan = studyPlan(cards, [pending, log(1)], first, first, 50 * hour);
  expect(plan.unit).toBe("Z01.03");
  expect(plan.current?.step).toBe(4);
  expect(plan.due.unit).toBe(first);
});
it("T05/T06 does not equate submitted or stale with self-check", () => {
  const song = initialSong();
  song.steps.forEach((s) => (s.mark = "checked"));
  const last = song.steps[9];
  last.mark = "submitted";
  expect(songProgress(song)).toMatchObject({
    checked: 9,
    submitted: 1,
    done: false,
  });
  last.mark = "skipped";
  expect(songProgress(song).done).toBe(false);
  last.note = "Sans voix";
  expect(songProgress(song)).toMatchObject({
    checked: 9,
    skipped: 1,
    done: true,
  });
  last.stale = true;
  expect(songProgress(song)).toMatchObject({
    stale: 1,
    done: false,
    skipped: 0,
  });
});

it("T09 boundaries do not grant independent practice from re-saving an earlier attempt", () => {
  for (const [hours, index] of [
    [48, 0],
    [168, 1],
  ] as const) {
    const start = hours * hour;
    const attempt = log(2, first, true, true);
    attempt.entry.challenge = index ? "week" : "recall";
    attempt.saved = new Date(start - 1).toISOString();
    const resaved = {
      ...attempt,
      revision: 3,
      saved: new Date(start + 1).toISOString(),
    };
    const due = (time: number, rows: RecordEntry[]) =>
      studyPlan(cards, [log(1), ...rows], first, first, time).dues.some(
        (d) => d.challenge === attempt.entry.challenge,
      );
    expect(due(start - 1, [])).toBe(false);
    expect(due(start, [])).toBe(true);
    expect(due(start + 1, [attempt, resaved])).toBe(true);
    expect(due(start + 1, [resaved])).toBe(false);
  }
});
it("T03 an explicit focus preserves the draft as an alternative", () => {
  const row = log(1, "Z01.03");
  row.entry.state = "submitted";
  const plan = studyPlan(
    cards,
    [row, log(1)],
    "Z01.03",
    "/practice/ear",
    50 * hour,
    true,
  );
  expect(plan.unit).toBe("/practice/ear");
  expect(plan.draft?.unit).toBe("Z01.03");
  expect(plan.due.unit).toBe(first);
});
