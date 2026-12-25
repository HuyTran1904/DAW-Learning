import { describe, expect, it, vi } from "vitest";
import { localDay, reviewDates, searchText } from "./studyReview";
import type { RecordEntry } from "./models";
const row = (
  delta: number,
  brief = 1,
  challenge = "main",
  independent = false,
) =>
  ({
    entry: {
      unit: "Z01.08",
      version: 91,
      state: "checked",
      brief,
      challenge,
      independent,
    },
    saved: new Date(Date.now() + delta).toISOString(),
  }) as RecordEntry;
describe("Study schedule", () => {
  it("uses first check, distinct challenges and a fixed UTC+7 calendar", () => {
    vi.useFakeTimers();
    try {
      vi.setSystemTime(new Date("2026-01-01T17:00:00Z"));
      const base = [row(0), row(90000)];
      for (const [index, hours] of [48, 168].entries()) {
        const at = hours * 3600000;
        for (const ms of [-1, 0, 1]) {
          const result = reviewDates([
            ...base,
            row(at + ms, 2, index ? "week" : "recall", true),
          ]);
          expect(result[index].done).toBe(ms >= 0);
          expect(result[1 - index].done).toBe(false);
          expect(result[index].at).toBe(Date.now() + at);
        }
      }
      expect(
        reviewDates([
          ...base,
          row(1000, 2, "recall", true),
          row(9e8, 2, "recall", true),
        ])[0].done,
      ).toBe(false);
      expect(localDay(reviewDates(base)[0].at)).toBe("2026-01-04");
      expect(reviewDates([...base, row(9e8, 2, "week")])[1].done).toBe(false);
    } finally {
      vi.useRealTimers();
    }
  });
  it("matches Vietnamese including đ", () =>
    expect(searchText("Độ Dài")).toBe("do dai"));
});
