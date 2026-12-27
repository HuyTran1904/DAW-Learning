import { expect, test } from "vitest";
import { drum, kits, padNames } from "./drums10";
import { inspectPcm } from "./pcm10";

for (const rate of [44100, 48000]) {
  test("drum bank at " + rate + " Hz", () => {
    expect(Object.keys(kits)).toHaveLength(12);
  });
  // Pads 7–12 use no kit selectors. Synthesize their PCM once per rate,
  // still check all 12 signatures for every bank.
  const shared = new Map<number, Float32Array>();
  test.each(Object.entries(kits))("drums " + rate + " Hz %s", (name, kit) => {
    const signatures = new Set<string>();
    for (let i = 0; i < 12; i++) {
      const pcm = shared.get(i) ?? drum(i, rate, kit);
      if (i >= 6) shared.set(i, pcm);
      const { rms, peak, dc } = inspectPcm(pcm);
      const label = name + "/" + padNames[i];
      expect(peak, label).toBeLessThan(0.99);
      expect(rms, label).toBeGreaterThan(0.003);
      expect(Math.abs(dc), label).toBeLessThan(0.005);
      expect(pcm[pcm.length - 1], label).toBe(0);
      signatures.add([rms.toFixed(5), peak.toFixed(4), pcm.length].join("-"));
    }
    expect(signatures.size, name).toBe(12);
  });
}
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
