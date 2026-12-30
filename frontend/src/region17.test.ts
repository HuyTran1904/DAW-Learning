import { expect, it } from "vitest";
import { db, region, match } from "./region17";
it("U08 regional peak and RMS match to within 0.01 dB without amplification", () => {
  const rate = 44100;
  const pcm = Float32Array.from({ length: rate * 2 }, (_, i) =>
    i < rate ? 0 : 0.25 * Math.sin((2 * Math.PI * 200 * i) / rate),
  );
  const loud = pcm.map((n) => n * 2);
  const a = region([pcm, pcm], rate, 1, 1)!,
    b = region([loud], rate, 1, 1)!;
  expect(a.peak).toBeCloseTo(0.25, 4);
  expect(a.rms).toBeCloseTo(0.25 / Math.sqrt(2), 5);
  expect(Math.abs(db(b.rms)! - db(a.rms)! - 6.02)).toBeLessThan(0.01);
  expect(match(a.rms, b.rms)).toEqual([1, 0.5]);
  expect(match(b.rms, a.rms)).toEqual([0.5, 1]);
  expect(match(region([pcm], rate, 0, 1)?.rms, b.rms)).toBeUndefined();
  expect(region([pcm], rate, 1, 0.24)).toBeUndefined();
  expect(region([pcm], rate, 1.01, 1)).toBeUndefined();
  expect(db(0)).toBeNull();
  expect(match(0.2, NaN)).toBeUndefined();
});
