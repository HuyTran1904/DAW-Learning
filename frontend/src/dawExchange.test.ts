import { test, expect } from "vitest";
import { emptyPiece } from "./foundationScore";
import { blank, seconds, eventsFor, sources } from "./dawExchange";
import type { PieceTake } from "./models";
test("T02 T05 clip wins over grid, tempo and inversion survive without modifying the piece", () => {
  const data = emptyPiece();
  data.bpm = 96;
  data.bars[6].kick = 1;
  data.bars[6].clip = {
    layer: "rhythm",
    notes: [
      { pitch: 36, tick: 0, track: "Kick", length: 174, velocity: 92 },
      { pitch: 39, tick: 367, track: "Clap", length: 83, velocity: 53 },
    ],
  };
  data.bars[7].harmony = 1;
  data.bars[7].inversion = 1;
  data.bars[8].clip = {
    layer: "line",
    notes: [
      { pitch: 61, tick: 117, track: "Piano", length: 277, velocity: 49 },
    ],
  };
  const copy = structuredClone(data);
  const src = sources([], [{ revision: 1, data } as PieceTake])[0];
  const n = eventsFor(src.d, { ...blank, layer: "Tất cả" });
  expect(n.filter((x) => x.layer === "Kick").map((x) => x.velocity)).toEqual([
    92,
  ]);
  expect(n.find((x) => x.layer === "Clap")?.tick).toBe(367);
  expect(n.filter((x) => x.layer === "Nền").map((x) => x.pitch)).toEqual([
    52, 55, 60,
  ]);
  expect(n.find((x) => x.pitch === 61)?.tick).toBe(3957);
  expect(seconds(9, blank)).toBe(20);
  expect(seconds(9, blank) - seconds(7, blank)).toBe(5);
  expect(data).toEqual(copy);
});

import { rehearsal } from "./DawLessons";
test("independent edits for groove, bass, chords, form", () => {
  const data = emptyPiece();
  data.bpm = 96;
  for (const b of data.bars) {
    b.kick = 1;
    b.bass[0] = 1;
    b.harmony = 1;
  }
  const src = sources([], [{ revision: 1, data } as PieceTake])[0];
  for (const lesson of [2, 3, 4, 5]) {
    const t = rehearsal(src, { ...blank, lesson }, 60, 96);
    expect(t.delta.length).toBeGreaterThan(0);
    const base = t.render("Tất cả", true).channels[0];
    expect(t.render().channels[0].some((v, i) => v !== base[i])).toBe(true);
  }
});

import { withoutLead } from "./videoDelivery";
import { mixdown } from "./productionAudio";
test("T11 backing uses original layers without lead, refuses stereo", () => {
  const data = emptyPiece();
  data.bars[0].kick = 1;
  data.bars[0].melody[0] = 1;
  const { d } = sources([], [{ revision: 1, data } as PieceTake])[0];
  d.rate = 44100;
  const kick = mixdown(d.mix, 0, 16, "Kick", false, d.rate).channels[0];
  const backing = withoutLead(d);
  expect(backing.channels[0].every((x, i) => x === kick[i])).toBe(true);
  expect(() =>
    withoutLead({
      ...d,
      external: { ...{} } as NonNullable<typeof d.external>,
    }),
  ).toThrow(/stem/);
});

import { sourcePcmWave, pcmWave } from "./pcm10";
test("24 kHz excerpts retain source rate without changing delivery presets", () => {
  const channels = [Float32Array.of(0, 0.1), Float32Array.of(0.1, 0)];
  expect(
    new DataView(sourcePcmWave(channels, 24000, 24)).getUint32(24, true),
  ).toBe(24000);
  expect(() => pcmWave(channels, 24000, 24)).toThrow();
  expect(() => sourcePcmWave(channels, 0, 24)).toThrow();
});
