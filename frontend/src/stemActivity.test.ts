import { expect, it } from "vitest";
import { activity, checkAlignment } from "./activityMetrics";
import type { SectionLevel } from "./models";

const section = (levels: (number | null)[]): SectionLevel => ({
  name: "Verse",
  start: 0.25,
  end: 1.5,
  db: -15,
  delta: null,
  levels,
});

it("weights partial windows, silence and threshold without inferring instruments", () => {
  const a = section([-30, null, null]),
    b = section([-30, -40, null]);
  const result = activity([a, b], -40, 16000);
  expect(result.peak).toBe(2);
  expect(result.mean).toBeCloseTo(0.8);
  expect(result.percent).toEqual([20, 60]);
  expect(activity([a, b], -39, 16000).mean).toBeCloseTo(0.4);
  expect(activity([a, b], -20, 16000).peak).toBe(0);
});
it("refuses incompatible time bases even when lengths appear similar", () => {
  const s = section([null, -40, null]);
  expect(checkAlignment([s], 16000, [s], 16000)).toBe(true);
  expect(checkAlignment([s], 16000, [s], 44100)).toBe(false);
  expect(checkAlignment([s], 16000, [{ ...s, end: 1.5000625 }], 16000)).toBe(
    false,
  );
  expect(checkAlignment([s], 16000, [section([-45])], 16000)).toBe(false);
  expect(checkAlignment([s], 16000, [], 16000)).toBe(false);
});
it("uses nearest frames with ties to even at odd rates", () => {
  const a = section([-20, null, null]);
  const rate = 11025;
  expect(activity([a], -40, rate).mean).toBeCloseTo(
    (5512 - 2756) / (16538 - 2756),
    8,
  );
});
