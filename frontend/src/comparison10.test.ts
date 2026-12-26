import { expect, test } from "vitest";
import { comparison, matchGain, monoClip, type Demo } from "./comparison10";
import { patches } from "./synth10";
import { padNames } from "./drums10";

const demo: Demo = {
  group: "Trống",
  kit: "Pop",
  name: "Kick",
  pitch: 60,
  velocity: 100,
  enhance: false,
  pedal: false,
  glide: 0,
  patch: patches.Lead,
};
test("A/B equal energy on the shared timeline, non-destructive", () => {
  for (const name of padNames) {
    const [a, b] = comparison({ ...demo, name });
    const energy = (clip: typeof a) =>
      clip.channels[0].reduce((sum, v) => sum + v * v, 0) / clip.rate;
    const before = energy(a);
    const [x, y] = matchGain(a, b);
    expect(Math.max(x, y)).toBe(1);
    expect(Math.min(x, y)).toBeGreaterThan(0);
    expect(before * x * x).toBeCloseTo(energy(b) * y * y, 8);
    expect(energy(a)).toBe(before);
    expect(a.rate).toBe(22050);
    expect(b.rate).toBe(48000);
  }
});
test("opposite polarity cancels on the mono monitor only", () => {
  const a = Float32Array.of(1, 0.25, -0.5);
  expect([
    ...monoClip({ rate: 48000, channels: [a, a.map((x) => -x)] }).channels[0],
  ]).toEqual([0, 0, 0]);
  expect(a[1]).toBe(0.25);
});
