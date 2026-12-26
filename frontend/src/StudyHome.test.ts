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
