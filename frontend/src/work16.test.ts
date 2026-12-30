import { expect, it } from "vitest";
import { render } from "./audio";
import { groove, idea, answers, withFields } from "./work16";

it("T01 four bars of sound with an isolated last-bar edit", () => {
  const base = idea();
  const a = render(groove(base.pads), 8000);
  const b = render(groove([0, 1, 0, 0]), 8000);
  expect(a.length).toBe(76800);
  expect(a.some((n) => n !== 0)).toBe(true);
  expect(a.subarray(0, 72000).every((n, i) => n === b[i])).toBe(true);
  expect(a.some((n, i) => n !== b[i])).toBe(true);
});
it("B2 retains the decision to keep A without mutating the previous snapshot", () => {
  const prev = withFields(idea(), { marker: "0:23", hypothesis: "Vào trễ" });
  const next = withFields(prev, {
    choice: "Giữ A",
    why: "Câu hát bị ngắt ở B",
  });
  expect(answers(prev).choice).toBeUndefined();
  expect(answers(next)).toMatchObject({ choice: "Giữ A", marker: "0:23" });
});

import { missingDelivery, outline, blankSheet, hasTake } from "./singer16";
it("T11 T13 no leakage of work notes, quote, name or payment in a simulated portfolio", () => {
  const notes = {
    versionC: "C",
    instrumental: "",
    vocal: "Đã kiểm",
    stemPlan: "Có hẹn",
    role: "Phối khí",
    take: "Giữ A",
    after: "Giữ bản C",
    changed: "0:36",
    control: "0:45",
    quote: "50000",
    why: "real@mail.com",
    source: "C:\\Users\\Me",
    decision: "private",
    credit: "Nguyễn ABC",
  };
  const draft = withFields(idea(), notes);
  expect(hasTake(draft)).toBe(false);
  expect(missingDelivery(notes).join(" ")).toMatch(/không giọng/);
  expect(missingDelivery(notes).join(" ")).toMatch(/stems/);
  const text = outline(draft, 1, true);
  expect(text).toContain("0:36");
  expect(text).toContain("Còn thiếu");
  expect(text).not.toMatch(/ABC|Users|mail|50000|private/);
  expect(blankSheet(2)).toContain("Không phân biệt được");
});
