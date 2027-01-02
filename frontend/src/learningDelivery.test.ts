import { expect, test } from "vitest";
import { chooseSession, type ReturnPoint } from "./SessionFocus";
import { initMix, mixdown } from "./productionAudio";
import { crop, type ProductionData } from "./productionDelivery";
import { region, type Comment } from "./productionReview";
import { inventory } from "./studyPack";
import { standard, specs } from "./videoDelivery";
import type { ReviewPlan, WaveProof } from "./models";
const wave: WaveProof = {
  peak: 0.1,
  channels: 2,
  seconds: 30,
  slot: "A",
  digest: "a".repeat(64),
  rate: 48000,
  subtype: "PCM_24",
};
const work: ProductionData = {
  mix: initMix(),
  unit: "Giây",
  marks: [0, 1],
  rate: 48000,
  step: 0,
  text: {},
  source: 0,
};
test("T02 T04 intent, cursor, due, cause and missing evidence", () => {
  const p: ReturnPoint = {
    book: { profile: "X", project: "Y" },
    kind: "piece",
    step: 2,
    cursor: 4,
    revision: 1,
    heard: "",
    hint: "",
    tab: "",
  };
  const r = {
    skill: "scale",
    challenge: 2000,
    ready: true,
    seed: 3000,
    recurring: "keys",
    correction: "Sửa phím",
  } as ReviewPlan;
  expect(chooseSession(4, p, [r], 10).target).toContain("production");
  expect(chooseSession(0, p, [r], 10).point).toBe(p);
  expect(chooseSession(0, null, [r], 10).label).toBe("Ôn ngắn");
  expect(chooseSession(0, null, [{ ...r, ready: false }], 10).label).toBe(
    "Sửa đúng chỗ",
  );
  const next = (x: Partial<ReviewPlan>) =>
    chooseSession(0, null, [{ ...r, recurring: "", ready: false, ...x }], 10)
      .label;
  expect(next({ formulas: 1 })).toBe("Dựng trên phím");
  expect(next({ independent: 1 })).toBe("Thử bằng tai");
  expect(next({ recognized: 1 })).toBe("Thử trong FL Studio");
});
test("T06 content inventory groups roles not filenames", () => {
  const items = inventory(
    [
      JSON.stringify({
        ...work,
        external: wave,
        reference: { ...wave, digest: "b".repeat(64) },
      }),
      JSON.stringify({ ...work, external: wave }),
    ],
    true,
  );
  expect(items).toHaveLength(2);
  expect(items[0].roles).toEqual(["Bản 1 · Nguồn", "Nháp · Nguồn"]);
});
test("T08 bar marks and old second 22 are not silently shifted", () => {
  const n = { unit: "Giây", start: 22, end: 22 } as Comment;
  expect(region(n, { ...work, external: wave }).from).toBe(21);
  expect(() =>
    region(n, { ...work, cut: { from: 12, seconds: 15 } }),
  ).toThrow();
  expect(region({ ...n, unit: "Ô", start: 2, end: 3 }, work).start).toBe(2.4);
});
test("T10 PCM duration is measured in frames with no implicit padding", () => {
  for (const [bpm, bars, seconds] of [
    [96, 12, 30],
    [96, 6, 15],
    [100, 12, 28.8],
  ]) {
    const mix = initMix();
    mix.piece.bpm = bpm;
    mix.piece.bars[0].kick = 1;
    const a = mixdown(mix, 0, bars, "Tất cả", true, 48000);
    expect(a.channels[0].length).toBe(seconds * 48000);
    if (bpm === 100) expect(() => crop(a, { from: 0, seconds: 30 })).toThrow();
  }
  for (const s of [15, 30])
    for (const delta of [-2401, -2400, 0, 2400, 2401])
      expect(specs(wave, s * 48000 + delta, false, s, standard)).toHaveLength(
        Math.abs(delta) > 2400 ? 1 : 0,
      );
  expect(specs(wave, 1440000, true, 30, standard)).toHaveLength(1);
});
test("T11 voice reduction is local and leaves ending and original intact", () => {
  const a = { rate: 48000, channels: [new Float32Array(5 * 48000).fill(0.2)] };
  const x = crop(a, { from: 0, seconds: 5, voice: 1, duck: -6 }).channels[0];
  expect(x[95000]).toBeCloseTo(0.1, 2);
  expect(x.at(-1)).toBe(a.channels[0][0]);
  expect(a.channels[0][95000]).toBeCloseTo(0.2);
});
