import { expect, test } from "vitest";
import { drum, kits, padNames } from "./drums10";
import { inspectPcm } from "./pcm10";

test.each([44100, 48000])("drum bank at %i Hz", (rate) => {
  expect(Object.keys(kits)).toHaveLength(12);
  for (const [name, kit] of Object.entries(kits)) {
    const signatures = new Set<string>();
    for (let i = 0; i < 12; i++) {
      const pcm = drum(i, rate, kit);
      const { rms, peak, dc } = inspectPcm(pcm);
      const label = name + "/" + padNames[i];
      expect(peak, label).toBeLessThan(0.99);
      expect(rms, label).toBeGreaterThan(0.003);
      expect(Math.abs(dc), label).toBeLessThan(0.005);
      expect(pcm[pcm.length - 1], label).toBe(0);
      signatures.add([rms.toFixed(5), peak.toFixed(4), pcm.length].join("-"));
    }
    expect(signatures.size, name).toBe(12);
  }
});
test("Repeatable timing and controllable velocity", () => {
  for (let i = 0; i < 12; i++) {
    const hard = drum(i, 48000, kits.Pop, 1);
    const soft = drum(i, 48000, kits.Pop, 0.4);
    expect(soft.length).toBe(hard.length);
    expect(inspectPcm(hard).rms).toBeGreaterThan(inspectPcm(soft).rms);
    const other = drum(i, 48000, kits.Pop, 1);
    expect(hard.every((v, k) => v === other[k], undefined)).toBe(true);
  }
});
