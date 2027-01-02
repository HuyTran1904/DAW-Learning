import { test, expect } from "vitest";
import { combine, stimulus, trial, type Stem } from "./dawMixing";
test("T08 padding and delay preserve originals", () => {
  const src = {
    audio: { channels: [Float32Array.of(0.25, 0.75)], rate: 2 },
    offset: 0,
    db: 0,
    mute: false,
  } as Stem;
  expect([
    ...combine([src, { ...src, offset: 0.5 }], 0, 2, true).channels[0],
  ]).toEqual([0.25, 1, 0.75]);
  expect(src.audio.channels[0][0]).toBe(0.25);
  expect(() =>
    combine([src, { ...src, audio: { ...src.audio, rate: 4 } }], 0, 2, false),
  ).toThrow();
});
test("T09 calibration with independent signal checks", () => {
  const sample = (i: number, b: boolean, m = false, fader = 0) =>
    stimulus(i, b, m, fader).channels[0];
  const diff = (i: number, t: number, m = false) =>
    sample(i, true, m)[t] - sample(i, false, m)[t];
  expect(diff(0, 30041)).toBe(0);
  expect(diff(0, 59041)).not.toBe(0);
  expect(sample(0, true, false, -6)[59041]).toBe(sample(0, false)[59041]);
  expect(diff(1, 49241)).not.toBe(0);
  expect(diff(2, 31841)).not.toBe(0);
  expect(diff(3, 41047)).toBe(0);
  expect(diff(3, 41047, true)).not.toBe(0);
  expect(trial(1).control).toBe(true);
  expect(trial(0).side).not.toBe(trial(5).side);
});
