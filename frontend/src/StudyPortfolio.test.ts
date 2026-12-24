import { describe, expect, it } from "vitest";
import type { Deliverable, StudyLog, Unit } from "./models";
import { missingWork, nextStudy } from "./StudyPortfolio";
import { styleBriefs } from "./styleBriefs";

const song = (id: number): Deliverable => ({
  name: "Dự án " + id,
  origin: "Nguồn thử",
  first: "Trước " + id,
  source: "scenario",
  response: "Đổi vị trí",
  final: "Sau " + id,
  receipt: "Ghi chú mở lại",
});
const attempt: StudyLog = {
  unit: "R05.10",
  version: 1,
  brief: 1,
  help: 0,
  state: "draft",
  marker: "",
  choice: "",
  reason: "",
  result: "",
  confidence: "",
  product: "",
  files: [],
  ratings: [-1, -1, -1, -1, -1, -1],
  context: "",
  feedback: "",
  timing: "",
  independent: false,
  works: [song(1), song(2), song(3)],
};
const lesson: Unit = {
  id: "R05.10",
  module: "EP",
  level: 5,
  legacy: [],
  prior: "R05.09",
  version: 1,
  minutes: 180,
  goal: "Bàn giao",
  listen: "Nghe lại",
  theory: "Tương phản",
  test: "Kiểm",
  fix: "So",
  transfer: "Đề khác",
  mode: 5,
  question: "Mốc?",
  method: "Đối chiếu",
};
describe("Independent practice decisions", () => {
  it("keeps lack of evidence separate from an observed difficulty", () => {
    expect(nextStudy(lesson, attempt, false)).toContain("ghi mốc");
    const base = { ...attempt, marker: "0:05" };
    expect(nextStudy(lesson, { ...base, ratings: [0, 2] }, false)).toContain(
      "R05.09",
    );
    expect(nextStudy(lesson, { ...base, ratings: [2, 0] }, false)).toContain(
      "khác biệt rõ hơn",
    );
    expect(nextStudy(lesson, { ...base, ratings: [2, 2] }, true)).toContain(
      "đề mới",
    );
    expect(
      nextStudy(lesson, { ...base, ratings: [2, 2], independent: true }, true),
    ).toContain("dự án khác");
  });
  it("requires three distinct works, first hand-in and subsequent manifest", () => {
    const ready = { ...attempt, handover: "manifest" };
    expect(missingWork(ready, false)).toContain("Nộp bản đầu");
    expect(missingWork(attempt, true)).toContain("Nộp bản đầu");
    expect(missingWork(ready, true)).toBe("");
    expect(
      missingWork(
        {
          ...ready,
          works: [song(1), song(2), { ...song(3), final: " SAU 1 " }],
        },
        true,
      ),
    ).toContain("trùng");
    expect(
      missingWork(
        { ...ready, works: [song(1), song(2), { ...song(3), receipt: " " }] },
        true,
      ),
    ).toContain("Bổ sung");
    expect(missingWork({ ...ready, unit: "F05.10" }, true)).toContain(
      "Bổ sung",
    );
  });
  it("distinguishes a style prompt from a catalog lesson", () => {
    expect(styleBriefs).toHaveLength(14);
    expect(
      new Set(
        styleBriefs.flatMap(([, listen, arrange, solo]) => [
          listen,
          arrange,
          solo,
        ]),
      ).size,
    ).toBe(42);
  });
});
