import { it, expect } from "vitest";
import { second, vocalPair, vocalTasks, type Task } from "./vocal10";
import { inspectPcm } from "./pcm10";
const x = new Float32Array(96000).map((_, i) => 0.7 * Math.sin(0.9 * i));
const y = x.map((_, i) => 0.52 * Math.cos(0.05 * i));
for (const t of Object.keys(vocalTasks) as Task[])
  it(t + " · audio only from supplied PCM", () => {
    if (second(t)) expect(vocalPair(t, x)).toBeNull();
    const [a, b] = vocalPair(t, x, y)!;
    expect(a.channels[0]).not.toBe(x);
    expect(inspectPcm(b.channels[0]).peak).toBeLessThan(0.91);
    expect(
      inspectPcm(b.channels[0].map((v, i) => v - a.channels[0][i])).rms,
    ).toBeGreaterThan(0.00001);
    if (t === "Ghép lượt") {
      expect(b.channels[0][40]).toBe(x[40]);
      expect(b.channels[0][91000]).toBe(y[91000]);
    }
    if (t === "Hơi thở") {
      expect(b.channels[0][400]).toBe(x[400]);
      expect(Math.abs(b.channels[0][48000])).toBeLessThan(Math.abs(x[48000]));
    }
  });
