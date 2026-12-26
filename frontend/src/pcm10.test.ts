import { expect, test } from "vitest";
import { headroom, inspectPcm, PcmCache, wave24 } from "./pcm10";

test("LRU bounded by actual byte length, hits refresh recency", () => {
  const cache = new PcmCache(8);
  const a = () => new Float32Array(1);
  const first = cache.sample("a", a);
  const second = cache.sample("b", a);
  expect(cache.sample("a", a)).toBe(first);
  cache.sample("c", a);
  expect(cache.sample("b", a)).not.toBe(second);
  cache.sample("large", () => new Float32Array(100));
  expect(cache.bytes).toBe(8);
  cache.clear();
  expect(cache.bytes).toBe(0);
});

test.each([44100, 48000])(
  "24 bit stereo interleaving and signed extrema at %i",
  (rate) => {
    const left = Float32Array.of(-1, 0, 1);
    const right = Float32Array.of(0.5, 0, -0.5);
    const d = new DataView(wave24([left, right], rate));
    expect(d.getUint32(24, true)).toBe(rate);
    expect(d.getUint16(34, true)).toBe(24);
    expect(d.getUint32(40, true)).toBe(18);
    expect([...new Uint8Array(d.buffer, 44)]).toEqual([
      0, 0, 128, 0, 0, 64, 0, 0, 0, 0, 0, 0, 255, 255, 127, 0, 0, 192,
    ]);
    const mono = new DataView(wave24([left], rate));
    expect(mono.byteLength).toBe(54);
    expect(mono.getUint32(40, true)).toBe(9);
    expect(mono.getUint32(4, true)).toBe(46);
    expect(() => wave24([left, new Float32Array(2)], rate)).toThrow();
    expect(() => wave24([Float32Array.of(1.01)], rate)).toThrow();
  },
);

test("bus does not lift low levels, preserves relative dynamics when overloaded", () => {
  const a = Float32Array.of(0.5, -0.25);
  expect([...headroom(a)]).toEqual([0.5, -0.25]);
  const b = headroom(Float32Array.of(2, -1));
  expect(b[0]).toBeCloseTo(0.92);
  expect(b[0] / b[1]).toEqual(-2);
  expect(() => inspectPcm(Float32Array.of(NaN))).toThrow();
});
