import { test, expect } from "vitest";
import { voice, hzFor, keyboards, basses } from "./voices10";
import { inspectPcm } from "./pcm10";
import { render } from "./audio";

test.each([44100, 48000])(
  "keyboard and bass dynamics and tuning %i",
  (rate) => {
    for (const [name, spec] of Object.entries({ ...keyboards, ...basses })) {
      const midi = name in basses ? 40 : 69;
      const pcm = voice(spec, midi, 110, rate, rate);
      const quiet = voice(spec, midi, 40, rate, rate);
      expect(pcm.length).toBe(rate);
      expect(Math.abs(pcm.at(-1)!)).toBe(0);
      const stats = inspectPcm(pcm);
      expect(stats.rms, name).toBeGreaterThan(inspectPcm(quiet).rms * 1.5);
      expect(stats.peak, name).toBeLessThan(0.98);
      expect(Math.abs(stats.dc), name).toBeLessThan(0.006);
      function at(f: number) {
        let x = 0,
          y = 0;
        for (let i = 0; i < rate; i++) {
          const a = (2 * Math.PI * i * f) / rate;
          x += pcm[i] * Math.sin(a);
          y += pcm[i] * Math.cos(a);
        }
        return Math.hypot(x, y);
      }
      expect(at(hzFor(midi)), name).toBeGreaterThan(
        Math.max(at(hzFor(midi - 1)), at(hzFor(midi + 1))) * 2,
      );
    }
  },
);
test("one isolated key starts and ends at its exact score positions", () => {
  const data = render(
    {
      bpm: 120,
      beats: 2,
      unit: 4,
      ppq: 480,
      notes: [
        { tick: 240, length: 240, pitch: 69, velocity: 80, track: "Piano" },
      ],
    },
    48000,
  );
  expect(data.slice(0, 12000).every((x) => !x)).toBe(true);
  expect(data.slice(12000, 12012).some((x) => x !== 0)).toBe(true);
  expect(data.slice(24000).every((x) => !x)).toBe(true);
});
