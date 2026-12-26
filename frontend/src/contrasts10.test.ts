import { describe, it, expect } from "vitest";
import { midi10 } from "./arrange10";
import {
  contrastScore,
  contrasts,
  renderContrast,
  instrument,
} from "./contrasts10";
import { matchGain } from "./comparison10";
import { inspectPcm } from "./pcm10";
import { lessonDemos } from "./lessonDemo10";

describe("Isolated comparisons", () => {
  const entries = Object.entries(contrasts);
  it("assigns distinct prompts, answers and event pairs", () => {
    expect(entries).toHaveLength(78);
    for (const select of entries.map(([, c]) => c)) {
      expect(select.a.length * select.b.length).toBeGreaterThan(0);
    }
    for (const column of [
      entries.map(([, c]) => c.ask),
      entries.map(([, c]) => c.reason),
      entries.map(([, c]) => JSON.stringify([c.a, c.b])),
    ])
      expect(new Set(column).size).toBe(entries.length);
  });
  it.each(entries)(
    "%s renders two distinct, finite, aligned and bounded signals",
    (id, c) => {
      expect(lessonDemos[id]).toBeUndefined();
      for (const h of [...c.a, ...c.b]) {
        expect(instrument(h)).toBeTruthy();
        expect(h.at).toBeGreaterThanOrEqual(0);
        expect(h.at).toBeLessThan(c.beats);
        expect(h.velocity).toBeGreaterThan(0);
        expect(h.velocity).toBeLessThanOrEqual(127);
        if (h.tone !== "pad")
          expect(h.at + h.length).toBeLessThanOrEqual(c.beats);
      }
      for (const row of [c.a, c.b]) {
        const score = contrastScore(c, row);
        const midi = midi10(score);
        expect([...midi.slice(33, 35)]).toEqual(
          id === "A03.06" ? [5, 3] : [4, 2],
        );
        const last = new Map<string, number>();
        for (const n of score.notes.sort((x, y) => x.tick - y.tick)) {
          const key = n.track + "-" + n.pitch;
          expect(n.tick).toBeGreaterThanOrEqual(last.get(key) ?? 0);
          expect(n.tick + n.length).toBeLessThanOrEqual(
            score.beats * score.ppq,
          );
          last.set(key, n.tick + n.length);
        }
      }
      const pair = renderContrast(c);
      const [ax, bx] = c.preserve ? [1, 1] : matchGain(...pair);
      const [a, b] = pair.map((p) => p.channels[0]);
      for (const ch of [a, b]) {
        expect(ch.length).toBe(c.beats * 24000);
        const r = inspectPcm(ch);
        expect(r.peak).toBeLessThan(0.781);
        expect(Math.abs(r.dc)).toBeLessThan(0.01);
        expect(r.rms).toBeGreaterThan(0.0001);
        expect(Math.abs(ch[ch.length - 1])).toBe(0);
      }
      expect(a.some((v, i) => Math.abs(ax * v - bx * b[i]) > 0.001)).toBe(true);
    },
  );
  it("keeps the count fixed and changes only kick three", () => {
    const [a, b] = renderContrast(contrasts["F01.04"]).map(
      (c) => c.channels[0],
    );
    expect(a.slice(0, 48000).every((x, i) => x === b[i])).toBe(true);
    expect(a.slice(48000, 53000).some((x, i) => x !== b[48000 + i])).toBe(true);
    expect(a.slice(96000).every((x, i) => x === b[96000 + i])).toBe(true);
  });
  it("keeps relative velocity, pitch and duration of unchanged voices in C/E", () => {
    const c = contrasts["F03.02"];
    expect(c.b.filter((n) => n.at === 4).map((n) => n.note)).toEqual([
      64, 67, 72,
    ]);
    expect(c.a.filter((n) => n.note !== 60)).toEqual(
      c.b.filter((n) => n.note !== 72 && n.note !== 60),
    );
  });
});
