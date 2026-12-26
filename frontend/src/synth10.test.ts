import { expect, test } from "vitest";
import { patches, shapes, synth } from "./synth10";
import { inspectPcm } from "./pcm10";

test.each([44100, 48000])(
  "preset envelopes, channels and bounds %i",
  (rate) => {
    for (const [name, p] of Object.entries(patches)) {
      const stereo = synth(p, 60, rate);
      for (const ch of stereo) {
        const { peak, rms, dc } = inspectPcm(ch);
        expect(peak, name).toBeLessThan(0.94);
        expect(rms, name).toBeGreaterThan(0.002);
        expect(Math.abs(dc), name).toBeLessThan(0.006);
        expect(ch.length).toBe(rate * 2);
        expect(Math.abs(ch.at(-1)!)).toBe(0);
      }
    }
  },
);
test("zero width collapses every shape to mono", () => {
  for (const shape of shapes) {
    const [left, right] = synth(
      { ...patches.Lead, shape, width: 0 },
      69,
      44100,
      0.4,
    );
    expect(left.every((v, i) => v === right[i])).toBe(true);
  }
});
