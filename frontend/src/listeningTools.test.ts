import { describe, expect, it } from "vitest";
import { matrices } from "./ListeningTools";

describe("Stereo audition matrix", () => {
  it.each([
    [1, 1, 1, 0],
    [1, -1, 0, 1],
    [0, 1, 0.5, -0.5],
    [1, 0, 0.5, 0.5],
    [0, 0, 0, 0],
  ])("L=%s R=%s", (l, r, mid, side) => {
    const outputs = (coefficients: readonly number[]) =>
      [0, 2].map((i) => l * coefficients[i] + r * coefficients[i + 1]);
    expect(outputs(matrices["Gốc"])).toEqual([l, r]);
    expect(outputs(matrices.Mid)).toEqual([mid, mid]);
    expect(outputs(matrices.Side)).toEqual([side, side]);
  });
});
