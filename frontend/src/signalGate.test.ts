import { it, expect } from "vitest";
import { SignalGate, hasSignal } from "./signalGate";
it("V04 short interval at boundary, no carry over after seek or mute", () => {
  const gate = new SignalGate(0.25);
  for (const x of [0, 0.05, 0.1, 0.1374])
    expect(gate.sample(x, true, true)).toBe(false);
  expect(gate.sample(0.1375, true, true)).toBe(true);
  for (const args of [
    [4, true, true],
    [4.05, false, true],
    [4.1, true, true],
    [4.2, true, false],
  ] as const)
    expect(gate.sample(args[0], args[1], args[2])).toBe(false);
  const pcm = [new Float32Array([0, 0, 0, 0.1])];
  expect(hasSignal(pcm, 4, 0, 0.75)).toBe(false);
  expect(hasSignal(pcm, 4, 0.75, 1)).toBe(true);
});
